import unittest
import io
import json
from unittest.mock import patch
import uyku_asistani as app

BOT = "Kontrol grubu olmadığı için iyileşmenin sohbet botundan kaynaklandığı söylenemez. Dijital terapiye bot eklenmesiyle ek yarar gösterilemedi."
CBT = "Uyku hijyeni eğitimi tek başına yeterli olmayabilir. Bilişsel davranışçı terapi uykuya ilişkin düşünce ve davranışları da ele alır."


def response(value):
    return io.BytesIO(json.dumps({"message":{"content":json.dumps(value)}}).encode())


class ModelTests(unittest.TestCase):
    def ask(self, question, value):
        trace = {}
        with patch.object(app.urllib.request, "urlopen", side_effect=lambda *a, **kw: response(value)) as api:
            answer, sources = app.answer_question(question, app.load_documents(), trace)
            payload = json.loads(api.call_args.args[0].data)
            self.assertEqual(payload["format"]["required"], ["ozet"])
            self.assertNotIn("stres", payload["messages"][0]["content"])
        return answer, [s["id"] for s in sources], trace

    def test_summary(self):
        a, ids, t = self.ask("Sohbet botları uykuya yardımcı olur mu?", {"ozet":BOT})
        self.assertEqual(ids, ["S02","S07"])
        self.assertIn(BOT, a)
        self.assertIn("30,9", a)
        self.assertIn("LLM", t["mode"])

    def test_cbt(self):
        a, ids, t = self.ask("Uyku hijyeni eğitimi ve bilişsel davranışçı terapi arasında ne fark var?", {"özet": CBT})
        self.assertEqual(ids, ["S12"])
        self.assertIn(CBT, a)
        self.assertFalse(t["reason"])

    def test_empty(self):
        a, ids, t = self.ask("Sohbet botları uykuya yardımcı olur mu?", {})
        self.assertIn("boş", t["reason"])
        self.assertNotIn("Model özeti", a)
        self.assertEqual(len(ids), 2)

    def test_unsafe(self):
        a, ids, t = self.ask("Sohbet botları uykuya yardımcı olur mu?", {"ozet":BOT+" Etki %88."})
        self.assertIn("kontrolünden", t["reason"])
        self.assertNotIn("88", a)

    def test_invalid_key(self):
        a, ids, t = self.ask("Uyku hijyeni eğitimi yeterli mi?", {"stres":"örnek"})
        self.assertIn("alanları", t["reason"])
        self.assertNotIn("Model özeti", a)

    def test_equivalent(self):
        text = "Kontrol grubu olmadığı için etkinin sohbet botundan kaynaklandığı söylenemez. Dijital terapiye bot eklenmesi ek bir yarar sağlamamıştır."
        a,ids,t = self.ask("Sohbet botları uykuya yardımcı olur mu?", {"ozet":text})
        self.assertIn(text,a)
        self.assertNotIn("first_issue",t)

    def test_retry_success(self):
        trace = {}
        with patch.object(app.urllib.request, "urlopen", side_effect=[response({"ozet":"Eksik."}),response({"ozet":BOT})]) as api:
            a, docs = app.answer_question("Uyku sohbet botları işe yarar mı?",app.load_documents(),trace)
            self.assertEqual(api.call_count,2)
            self.assertIn(trace["first_issue"],json.loads(api.call_args.args[0].data)["messages"][0]["content"])
            self.assertIn("İkinci deneme",trace["mode"])
            self.assertIn(BOT,a)

    def test_retry_failure(self):
        trace = {}
        bad = BOT + " Ek fayda sağladı."
        with patch.object(app.urllib.request, "urlopen", side_effect=lambda *a, **kw:response({"ozet":bad})) as api:
            a,docs = app.answer_question("Uyku sohbet botları işe yarar mı?",app.load_documents(),trace)
            self.assertEqual(api.call_count,2)
            self.assertNotIn(bad,a)
            self.assertIn("kanıtlanmış",trace["reason"])
            self.assertNotIn(trace["reason"],a)
            self.assertEqual([d["id"] for d in docs],["S02","S07"])

    def test_missing_benefit(self):
        text = "Kontrol grubu bulunmadığı için sohbet botunun katkısı bilinmiyor. Terapiye ek yarar sağladı."
        a,ids,t = self.ask("Sohbet botları uykuya yardımcı olur mu?",{"ozet":text})
        self.assertNotIn(text,a)
        self.assertIn("kontrolünden",t["reason"])
        self.assertNotIn("kontrolünden",a)
        self.assertEqual(ids, ["S02","S07"])

    def test_therapy_retry(self):
        with patch.object(app.urllib.request, "urlopen", side_effect=[response({"ozet":"Uyku hijyeni eğitimi tek başına yeterlidir ve kesin sonuç verir."}),response({"ozet":CBT})]) as api:
            a,docs = app.answer_question("Uyku hijyeni eğitimi yeterli mi?",app.load_documents())
            self.assertEqual(api.call_count,2)
            self.assertIn(CBT,a)
