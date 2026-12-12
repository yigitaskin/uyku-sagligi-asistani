"""Yerel testler. Ollama yerine örnek API yanıtları kullanılır."""
import io
import json
import unittest
from unittest.mock import patch
import uyku_asistani as app


def fake_model(request, timeout):
    payload = json.loads(request.data)
    assert payload["format"]["type"] == "object"
    context = json.loads(payload["messages"][1]["content"])
    assert context["kanitlar"]
    evidence = context["kanitlar"]
    if payload["format"]["required"] == ["ozet"]:
        from test_model import BOT, CBT
        evidence = {"ozet": BOT if "bot" in evidence else CBT}
    message = {"content": json.dumps(evidence)}
    return io.BytesIO(json.dumps({"message": message}).encode())


class SleepTests(unittest.TestCase):
    def setUp(self):
        self.docs = app.load_documents()
        mock = patch.object(app.urllib.request, "urlopen", side_effect=fake_model)
        self.api = mock.start()
        self.addCleanup(mock.stop)

    def check(self, question, ids, *parts):
        text, docs = app.answer_question(question, self.docs)
        self.assertEqual({d["id"] for d in docs}, set(ids))
        for d in docs:
            self.assertIn("["+d["id"]+"]", text)
            self.assertRegex(d["doi"], r"^10\.\d+/.+")
            self.assertTrue(d["pmid"].isdigit())
        for part in parts:
            self.assertIn(part, text)
        self.assertNotIn("%45", text)
        self.assertNotIn("###", text)
        if not ids:
            self.api.assert_not_called()
        return text

    def test_basic(self):
        self.check("Kafein tüketimi uyku kalitesini nasıl etkiler?", ["S11"], "45 dakika kısaldı")

    def test_measures(self):
        self.check("Kafein tüketimi uyku verimliliğini yüzde kaç azaltır ve derin uyku süresini kaç dakika kısaltır?", ["S11"], "%7 azaldı", "11,4 dakika kısaldı")

    def test_phone(self):
        self.check("Gece yatakta telefonla uğraşıyorum, sonra da bir türlü uykum gelmiyor. Bunun sebebi ne olabilir?", ["S08"], "ekran")

    def test_typos(self):
        self.check("geceleri uyuyamıyom sabahlarıda çok yorgun kalkıyom bunun sebebi ne olablir", ["S14"], "sabah yorgun", "sağlık uzmanı")

    def test_multiple(self):
        self.check("Akşamları kahve içiyorum, yatmadan önce telefon kullanıyorum ve her gün farklı saatlerde uyuyorum. Bu üç alışkanlık uyku kalitemi nasıl etkiler ve bunları düzeltmek için ne yapabilirim?", ["S08","S11","S14"], "ekran","saatlerde","erken")

    def test_unrelated(self):
        self.check("Türkiye'nin başkenti neresidir?", [], app.NO_DATA)

    def test_unsupported(self):
        self.check("Mor renkli bir yastıkta uyumak, beyaz renkli bir yastıkta uyumaya göre derin uyku süresini yüzde kaç artırır?", [], app.NO_NUMBER)
        self.check("Yastık rengi uykuyu etkiler mi?", [], app.NO_DATA)

    def test_duration(self):
        self.check("Yetişkinler için uyku süresi önerisi nedir?", ["S15"], "7 saat")

    def test_latency(self):
        self.check("Kahve uykuya dalma süresini kaç dakika uzatır?", ["S11"], "9 dakika uzadı")

    def test_abstain(self):
        self.api.side_effect = lambda *a, **kw: io.BytesIO(json.dumps({"message":{"content":'{"secim":[]}'}}).encode())
        self.assertEqual(app.answer_question("RAG nedir?",self.docs),(app.NO_DATA,[]))

    def test_student(self):
        self.check("22 yaşında bir üniversite öğrencisiyim. Günde 5 saat uyuyorum. Bu süre benim için yeterli mi, kaç saat uyumam gerekiyor?", ["S15"], "5 saatlik uyku önerilen alt sınırın altında", "7 saat")

    def test_stress(self):
        self.check("Sınav dönemlerinde çok stresli oluyorum ve geceleri uykuya dalmakta zorlanıyorum. Stres uyku kalitemi nasıl etkiliyor ve bunu azaltmak için neler yapabilirim?", ["S14"], "gergin", "gevşeme")

    def test_sports(self):
        self.check("Haftada 4 gün ağırlık antrenmanı yapıyorum. Düzenli egzersiz yapmak uyku kalitemi artırır mı? Gece yatmadan hemen önce spor yapmak uykumu olumsuz etkiler mi?", ["S14"], "egzersiz", "geç saat", "ağırlık")

    def test_cbt(self):
        self.check("Uyku hijyeni eğitimi almak uykusuzluk problemini çözmek için tek başına yeterli midir? Bilişsel davranışçı terapiyle arasında ne fark vardır?", ["S12"], "yeterli olmayabilir", "düşünceleri")

    def test_bot(self):
        self.check("Yapay zekâ destekli sohbet botları uyku kalitesini iyileştirmede gerçekten etkili midir? Bu konuda yapılmış bilimsel araştırmaların sonuçları nelerdir?", ["S02","S07"], "Kontrol grubu", "129 kişilik", "artırmadı")

    def test_minor(self):
        self.check("15 yaşındayım kaç saat uyumalıyım?", [], app.NO_NUMBER)

    def test_changed_numbers(self):
        with patch.object(app,"generate",return_value={"derin":"%45 arttı", "S99":"asılsız"}):
            self.check("Kafein derin uykuyu kaç dakika kısaltır?",["S11"],"11,4 dakika")

    def test_paraphrase(self):
        draft = "Stres, zihinsel ve bedensel gerginliği artırabilir. Bu da uykuya dalmayı zorlaştırabilir."
        with patch.object(app,"generate",return_value={"stres":draft}):
            self.check("Stres uykuyu nasıl etkiler?",["S14"],draft,"gevşeme")

    def test_direct_duration(self):
        with patch.object(app, "generate", side_effect=AssertionError("Model çağrılmamalı")):
            self.test_student()
            self.check("30 yaşındayım 8 saat uyuyorum, yeterli mi?", ["S15"], "karşılıyor")

    def test_missing_source(self):
        docs = [d for d in self.docs if d["id"] != "S15"]
        self.assertEqual(app.answer_question("22 yaşındayım, kaç saat uyumalıyım?", docs)[1], [])

    def test_mixed_empty(self):
        with patch.object(app, "generate", return_value={}):
            self.check("22 yaşındayım kaç saat uyumalıyım ve stres uykumu etkiler mi?", ["S15","S14"], "7 saat", "gevşeme", "Kayıtlı kaynak")

    def test_unicode_key(self):
        with patch.object(app, "generate", return_value={" DÜZEN ": "Özet"}):
            self.check("Düzensiz uyku saatleri nasıl etkiler?", ["S14"], "saat")

    def test_empty_therapy(self):
        with patch.object(app, "generate", return_value={}):
            self.test_cbt()

    def test_wrong_keys_bot(self):
        with patch.object(app, "generate", return_value={"cevap": "S05"}):
            self.test_bot()

    def test_bad_json(self):
        self.api.side_effect = lambda *a, **kw: io.BytesIO(b'{"message":{"content":"bad"}}')
        self.check("Uyku hijyeni eğitimi tek başına yeterli mi?", ["S12"], "Kayıtlı kaynak", "yeterli olmayabilir")

    def test_offline(self):
        self.api.side_effect = app.urllib.error.URLError("offline")
        self.check("Uyku hijyeni nedir?", ["S08"], "Kayıtlı kaynak")

    def test_no_therapy_paper(self):
        docs = [d for d in self.docs if d["id"] != "S12"]
        self.assertEqual(app.answer_question("Uyku hijyeni eğitimi tek başına yeterli mi?",docs), (app.NO_DATA, []))
        self.api.assert_not_called()

    def test_bm25(self):
        self.assertEqual(app.retrieve("RAG nedir?", self.docs)[0]["id"] in {"S03","S04"}, True)


if __name__ == "__main__":
    unittest.main()
