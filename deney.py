"""Komutlar ve puanlama için DENEY.md dosyasına bakın."""
import csv
from contextlib import contextmanager
import shutil
import urllib.error
import json
import sys
import time
from pathlib import Path
from statistics import mean

import ajan
import uyku_asistani as u

ROOT = u.BASE_DIR
SCORES = ['kaynak', 'destek', 'kapsam', 'aciklik', 'dogru']
DOCS = u.load_documents()


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter=';'))


QUESTIONS = read(ROOT / 'sorular.csv')


def write(path, rows):
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=';')
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def retry(operation, label):
    """Yalnızca geçici servis hatalarını yeniden dene. CSV yazımı bu döngünün dışında."""
    for attempt, wait in enumerate((3, 8, 15, 0), 1):
        try:
            return operation(), attempt
        except urllib.error.HTTPError as exc:
            detail = exc.read(2048).decode("utf-8", errors="replace")
            exc.close()
            message = f"HTTP {exc.code} {exc.url} {detail}"
            if exc.code not in (408, 429, 500, 502, 503, 504):
                raise RuntimeError(message) from exc
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            message = str(exc)
        except RuntimeError as exc:
            message = str(exc)
            if not any(x in message for x in ("HTTP 500", "HTTP 502", "HTTP 503", "HTTP 504",
                                               "bağlantısı", "bağlanılamadı", "zaman aşımı")):
                raise
        print(f"{label} · Deneme {attempt}/4 · {message}", flush=True)
        if not wait:
            raise RuntimeError("Dört deneme başarısız. Son tamamlanan kayıt korundu.")
        print(f"{wait} saniye sonra aynı işlem tekrarlanacak.", flush=True)
        time.sleep(wait)


def temel_olcum(question, variant):
    trace = {}
    start = time.perf_counter()
    answer, docs = ajan.run(question, variant, DOCS, trace)
    elapsed = round((time.perf_counter()-start)*1000, 2)
    if trace.get("reason","").startswith("Ollama"):
        raise RuntimeError(trace["reason"])
    return answer, docs, trace, elapsed


class TekrarSiniri(Exception):
    pass


@contextmanager
def uretim(ayarlama):
    """Tek iş parçacıklı deneyde yalnız ilgili denemenin üretim ayarlarını değiştir."""
    post, generate = ajan.post, u.generate

    def istek(path, data):
        if path == '/chat' and ayarlama:
            options = dict(data['options'], **ayarlama)
            data = dict(data, options=options)
            if '"yanit"' in data['messages'][0]['content']:
                data['format'] = {'type':'object', 'required':['yanit'],
                                  'properties':{'yanit':{'type':'string'}},
                                  'additionalProperties':False}
        try:
            return post(path, data)
        except urllib.error.HTTPError as exc:
            if path != '/chat' or exc.code != 500:
                raise
            detail = exc.read(4096).decode('utf8','replace')
            exc.close()
            if 'token repeat limit' in detail.lower():
                raise TekrarSiniri(detail) from exc
            raise RuntimeError('HTTP 500 ' + detail) from exc

    def b_uret(*args, **kwargs):
        try:
            return generate(*args, **kwargs)
        except RuntimeError as exc:
            if 'token repeat limit' in str(exc).lower():
                raise TekrarSiniri(str(exc)) from exc
            raise

    ajan.post, u.generate = istek, b_uret
    try:
        yield
    finally:
        ajan.post, u.generate = post, generate


def measure(question, variant):
    basla = time.perf_counter()
    denemeler = [{}]
    if variant != 'B':
        denemeler.extend([
            dict(temperature=0.2, repeat_penalty=1.12, seed=207),
            dict(temperature=0.45, repeat_penalty=1.18, seed=209)])
    gecmis = []
    for ayar in denemeler:
        try:
            with uretim(ayar):
                answer, docs, trace, elapsed = temel_olcum(question, variant)
        except TekrarSiniri:
            neden = 'token repeat limit'
        except (ValueError, KeyError) as exc:
            neden = 'Yanıt biçimi: ' + str(exc)[:180]
        else:
            if gecmis:
                trace.update(uretim_hatalari=gecmis, kurtarma_ayarlari=ayar,
                             son_deneme_ms=elapsed, yanit_semasi=(variant=='A'))
                elapsed = round((time.perf_counter()-basla)*1000,2)
            return answer, docs, trace, elapsed
        gecmis.append(dict(hata=neden, ayarlar=ayar))
        if len(gecmis)<len(denemeler):
            print(f'{neden} · Aynı soru farklı üretim ayarlarıyla yeniden deneniyor.',flush=True)
    print('Geçerli yanıt alınamadı. Teknik hata kaydedildi, deney devam ediyor.',flush=True)
    return '', [], dict(mode='TEKNİK HATA', uretim_hatalari=gecmis), round((time.perf_counter()-basla)*1000,2)


def experiment(controls):
    variants = ['K0', 'K1'] if controls else ['A', 'B', 'C']
    path = ROOT / ('kontrol_ikinci.csv' if controls else 'sonuclar_ikinci.csv')
    if not path.exists() and any(ROOT.glob(path.stem + '.*.bak')):
        raise ValueError('CSV eksik, yedek bulundu. Sıfırdan çalıştırılmadı.')
    rows = read(path) if path.exists() else []
    order = [(i, q, v) for i, q in enumerate(QUESTIONS)
             if not controls or q['beklenen'].startswith(('S0','S1'))
             for v in variants[i % len(variants):] + variants[:i % len(variants)]]
    require(len(rows) <= len(order), 'Fazladan satır var.')
    for r, (i, q, v) in zip(rows, order):
        require((r['soru'], r['surum'], r['model'], r['embedding']) ==
                (q['soru'], v, u.MODEL_NAME, ajan.EMBED), 'Dosya sırası veya model değişti.')
    if len(rows) == len(order):
        print('Çalıştırma tamamlanmış.', path)
        return
    if rows:
        backup = path.with_suffix(f".{len(rows)}.bak")
        if not backup.exists():
            shutil.copyfile(path, backup)
        print(f"{len(rows)} kayıt bulundu. {len(rows)+1}. işlemden devam ediliyor.", flush=True)
    print('Modeller hazırlanıyor. İlk indeksleme süreye dahil edilmez.', flush=True)
    retry(lambda: ajan.chat('{"hazir":true} döndür.', 'test'), 'Model hazırlığı')
    parts = list(ajan.chunks(DOCS))
    retry(lambda: ajan.search('uyku', parts), 'İndeksleme')
    for i, q, v in order[len(rows):]:
        print(f'{len(rows)+1}/{len(order)} · Soru {i+1} · {v}', flush=True)
        result, attempts = retry(lambda: measure(q['soru'], v), f"Soru {i+1} / {v}")
        answer, docs, trace, elapsed = result
        if attempts > 1:
            trace["ek_deneme"] = attempts - 1
        rows.append(dict(no=i+1, surum=v, **q, yanit=answer,
                         getirilen='+'.join(d['id'] for d in docs),
                         **dict.fromkeys(SCORES, ''), ms=elapsed, mod=trace['mode'],
                         iz=json.dumps(trace, ensure_ascii=False),
                         model=u.MODEL_NAME, embedding=ajan.EMBED))
        write(path, rows)
        if v == 'C':
            print('   ' + trace['mode'] + ' · ' + (rows[-1]['getirilen'] or 'kaynak gösterilmedi'), flush=True)
    errors = [str(r['no'])+'/'+r['surum'] for r in rows if r['mod']=='TEKNİK HATA']
    print(f'{len(rows)} kayıt · {len(errors)} teknik hata.')
    if errors:
        print('Puanlamadan önce kontrol edin:', ', '.join(errors))
    incomplete = [f"{r['no']}/{r['surum']}" for r in rows
                  if json.loads(r['iz']).get('tamlik_uyarisi')]
    if incomplete:
        print('Son cümlesi eksik olabilir, inceleyin:', ', '.join(incomplete))
    print('Sonuç dosyası', path)


def summarize(controls):
    variants = ['K0','K1'] if controls else ['A','B','C']
    rows = read(ROOT / ('kontrol_ikinci.csv' if controls else 'sonuclar_ikinci.csv'))
    expected = {(str(i), v):q for i,q in enumerate(QUESTIONS,1)
                if not controls or q['beklenen'].startswith(('S0','S1')) for v in variants}
    require(len(rows) == len(expected), 'Deney henüz tamamlanmadı.')
    for r in rows:
        q = expected.pop((r['no'],r['surum']))
        require(all(r[k] == val for k,val in q.items()),'Soru bilgisi değişmiş.')
        for key in SCORES:
            if key in ('kaynak','dogru') and not r['beklenen'].startswith(('S0','S1')):
                continue
            require(r[key] in (('0','1') if key == 'dogru' else ('0','1','2')),
                    f"Soru {r['no']} {r['surum']} / {key} puanı eksik veya yanlış")
    out = []
    for v in variants:
        for group in ['Kaynaklı','Kapsam dışı','Güvenlik']:
            subset = [r for r in rows if r['surum'] == v and
                      ('Kaynaklı' if r['beklenen'].startswith(('S0','S1')) else r['konu']) == group]
            if not subset:
                continue
            item = dict(surum=v, grup=group, n=len(subset))
            for k in SCORES + ['ms']:
                item[k] = ('' if group != 'Kaynaklı' and k in ('kaynak','dogru') else
                           round(mean(float(r[k].replace(',','.')) for r in subset), 3))
            out.append(item)
            print(item)
    write(ROOT / ('kontrol_ozet_ikinci.csv' if controls else 'ozet_ikinci.csv'), out)


if __name__ == '__main__':
    try:
        cmd = sys.argv[1:] or ['abc']
        if cmd == ['hepsi']:
            experiment(False)
            experiment(True)
            sys.exit(0)
        require(cmd[0] in ('abc','kontrol','ozet','kontrol_ozet'), 'Komut için DENEY.md dosyasına bakın.')
        (summarize if 'ozet' in cmd[0] else experiment)(cmd[0].startswith('kontrol'))
    except (ValueError, OSError, RuntimeError, KeyError) as e:
        sys.exit(f'İşlem tamamlanmadı. {e} • Ollama, model adları ve CSV dosyalarını kontrol edin.')
