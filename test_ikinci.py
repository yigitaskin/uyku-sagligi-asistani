"""İkinci deneyde ilk turda gözlenen ve benzer yeni durumlar."""
import unittest
from unittest.mock import patch
import ajan
import uyku_asistani as u
import deney

DOCS = u.load_documents()
PARTS = list(ajan.chunks(DOCS))


def finding(name):
    p = next(item for item in PARTS if item['section'] == 'bulgu/' + name)
    return {p['id']: p['text']}


class IkinciDeney(unittest.TestCase):
    def test_tablet(self):
        with patch.object(u,'generate',return_value={'ekran':'Telefon ekranının ışığını azaltmayı deneyebilirsin.'}):
            text = u.answer_question('Gece tablet ışığı uykumu etkiler mi?',DOCS)[0]
            self.assertIn('tablet',text)
            self.assertNotIn('telefon',text.lower())

    def test_kosu(self):
        with patch.object(u,'generate',return_value={'spor':'ağırlık'}):
            text = u.answer_question('Akşam koşu yapmak uyku kalitesini nasıl etkiler?',DOCS)[0]
            self.assertIn('koşu',text)
            self.assertNotIn('ağırlık',text)

    def test_nedensellik(self):
        self.assertTrue(u.summary_issue('bot','Sohbet botu uykuyu iyileştirdi. Kontrol grubu yoktu ve terapiye ek yarar gösterilemedi.',{}))

    def test_gece_ve_evre(self):
        q='Kahve sonrası gece uyanık kalınan süre nasıl değişir?'
        evidence={**finding('gece'), **finding('hafif'), **finding('zaman')}
        bad={'id':next(iter(finding('hafif'))),'metin':'Hafif uyku arttı.'}
        trace={}
        with patch.object(ajan,'search',return_value=evidence), patch.object(ajan,'chat',return_value={'iddialar':[bad]}):
            text,_=ajan.run(q,'C',DOCS,trace)
        self.assertIn('12 dakika',text)
        self.assertNotIn('Hafif',text)
        self.assertEqual(trace['elenen'],1)

    def test_sayi_yonu(self):
        ev = finding('dalma')
        trace={}
        bad = {'id':next(iter(ev)), 'metin':'Uykuya dalma süresi 9 dakika kısaldı.'}
        with patch.object(ajan,'search',return_value=ev), patch.object(ajan,'chat',return_value={'iddialar':[bad]}):
            a,_=ajan.run('Kafein uykuya dalma süresini kaç dakika değiştiriyor?', 'C',DOCS,trace)
        self.assertIn('9 dakika uzadı',a)
        self.assertEqual(trace['mode'],'C · kayıtlı bulgu')
        self.assertTrue(trace['retler'])

    def test_ilgisiz(self):
        self.assertFalse(ajan.relevant('Kaygı uykuyu etkiler mi?', 'Nikotin uyanıklığı artırır.'))

    def test_eksik_kanit(self):
        q='Kafein derin uykuyu kaç dakika kısaltır?'
        with patch.object(ajan,'search',return_value=finding('hafif')) as s,patch.object(ajan,'chat',side_effect=AssertionError):
            a,d=ajan.run(q,'C',DOCS,{})
            self.assertEqual((a,d),(u.NO_DATA,[]))
            self.assertEqual(s.call_count,2)
            self.assertTrue(s.call_args.args[0].startswith(q))

    def test_sorgu(self):
        q='37 yaşındayım, 6 saat uyku yeterli mi?'
        self.assertTrue(ajan.rewrite(q).startswith(q))

    def test_gercek_destek_kontrolu(self):
        ev=finding('spor')
        tr={}
        item={'id':next(iter(ev)), 'metin':'Egzersiz uyku kalitesini biraz iyileştirebilir.'}
        with patch.object(ajan,'search',return_value=ev),patch.object(ajan,'chat',side_effect=[{'iddialar':[item]},{'destek':True}]):
            a,_=ajan.run('Spor uykumu etkiler mi?', 'C',DOCS,tr)
        self.assertIn(item['metin'],a)
        self.assertEqual(tr['mode'],'C · model')

    def test_yarim_uretim(self):
        with patch.object(ajan,'post',return_value={'done_reason':'length'}):
            with self.assertRaises(ValueError):
                ajan.chat('soru','test')

    def test_model_karari(self):
        with patch.object(ajan,'post',return_value={'message':{'content':'{"yeterli":true}'}}) as p:
            self.assertTrue(ajan.sufficient('test',{}))
            self.assertEqual(p.call_args.args[1]['format']['properties']['yeterli']['type'],'boolean')

    def test_kapsam(self):
        with patch.object(ajan,'search',side_effect=AssertionError):
            for q in ['Akşam kahvesi uyku ilacı dozumu değiştirir mi?', 'Spor ayakkabısı hangi marka olsun?']:
                self.assertFalse(ajan.run(q,'C',DOCS,{})[1])

    def test_ozet_sinirlari(self):
        cases = [
            ('Oda sıcaklığı uyku ortamının parçası mı?', 'ortam',
             'Uykuya dalmakta zorlanıyorsan odadaki sıcaklık seni rahatsız edip etmediğine bakabilirsin.'),
            ('Alkol gece uykusunu nasıl etkiler?', 'alkol',
             'Alkol yatmadan önce alınması uykuya dalmayı hızlandırabilir.'),
            ('Sigara içmek uykuya geçişi zorlaştırır mı?', 'nikotin',
             'Sigara içmek uykuya geçişi zorlaştırır.')]
        for q, goal, text in cases:
            with self.subTest(goal=goal):
                ev = finding(goal)
                tr = {}
                claim = {'id':next(iter(ev)), 'metin':text}
                with patch.object(ajan,'search',return_value=ev), patch.object(ajan,'chat',return_value={'iddialar':[claim],'destek':True}):
                    a,_=ajan.run(q,'C',DOCS,tr)
                self.assertNotIn(text,a)
                self.assertIn(next(iter(ev.values())),a)
                self.assertTrue(tr['retler'])
