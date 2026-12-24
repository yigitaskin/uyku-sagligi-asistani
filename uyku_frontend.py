"""Yerel web arayuzu: uyku_asistani.py içindeki LLM + RAG backend'ini kullanır."""

from __future__ import annotations

import json
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from uyku_asistani import answer_question, load_documents, MODEL_NAME


BASE_DIR = Path(__file__).resolve().parent
HOST = "127.0.0.1"
PORT = 8765
DOCUMENTS = load_documents()


PAGE = r"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Uyku Sağlığı Asistanı</title>
  <style>
    :root { color-scheme: light; --ink:#17313b; --muted:#5e747b; --teal:#176e70; --mint:#e7f2ed; --line:#d8e4df; --paper:#fbfcf8; }
    * { box-sizing:border-box }
    body { margin:0; min-height:100vh; color:var(--ink); background:linear-gradient(145deg,#e5f0eb 0%,#f7f8f2 48%,#e9f0f1 100%); font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif; }
    main { width:min(900px,calc(100% - 32px)); margin:42px auto; }
    .brand { display:flex; align-items:center; gap:14px; margin-bottom:24px }
    .brand-mark { display:grid; place-items:center; width:48px; height:48px; border-radius:16px; color:#fff; background:var(--teal); font-size:24px }
    .eyebrow { margin:0; color:var(--teal); font-size:12px; font-weight:750; letter-spacing:.14em; text-transform:uppercase }
    h1 { margin:1px 0 0; font-size:clamp(25px,4vw,36px); letter-spacing:-.035em; line-height:1.15 }
    .card { padding:clamp(20px,4vw,34px); border:1px solid rgba(216,228,223,.9); border-radius:24px; background:rgba(255,255,252,.88); box-shadow:0 18px 50px rgba(30,63,67,.09); }
    .intro { max-width:700px; margin:0 0 24px; color:var(--muted) }
    label { display:block; margin-bottom:8px; font-size:14px; font-weight:700 }
    textarea { display:block; width:100%; min-height:112px; resize:vertical; padding:15px 16px; border:1px solid var(--line); border-radius:14px; color:var(--ink); background:#fff; font:inherit; outline:none; transition:border .15s,box-shadow .15s }
    textarea:focus { border-color:var(--teal); box-shadow:0 0 0 3px rgba(23,110,112,.12) }
    .actions { display:flex; align-items:center; justify-content:space-between; gap:12px; margin-top:14px }
    .hint { color:var(--muted); font-size:13px }
    button { border:0; border-radius:12px; padding:12px 20px; color:white; background:var(--teal); font:700 15px system-ui,sans-serif; cursor:pointer; transition:transform .15s,background .15s }
    button:hover { background:#105d60; transform:translateY(-1px) }
    button:disabled { opacity:.65; cursor:wait; transform:none }
    .examples { display:flex; flex-wrap:wrap; gap:8px; margin-top:18px }
    .example { padding:7px 11px; border:1px solid var(--line); border-radius:999px; color:var(--teal); background:#f6faf7; font-size:13px; cursor:pointer }
    .example:hover { background:var(--mint) }
    #status { min-height:24px; margin:16px 0 0; color:var(--muted); font-size:14px }
    #result { display:none; margin-top:22px }
    .answer-card { padding:22px; border:1px solid var(--line); border-radius:18px; background:white }
    .answer-card h2 { margin:0 0 12px; font-size:18px }
    #answer { overflow-wrap:anywhere }
    #sources { display:grid; gap:10px; margin-top:14px }
    .source { padding:14px 16px; border:1px solid var(--line); border-radius:14px; background:#f9fbf8 }
    .source-title { margin:0 0 7px; font-size:14px; font-weight:700 }
    .source-meta { color:var(--muted); font-size:13px }
    .source-links { display:flex; gap:14px; margin-top:7px; font-size:13px }
    a { color:var(--teal); font-weight:650; text-decoration:none }
    a:hover { text-decoration:underline }
    .notice { margin:20px 4px 0; color:#64777b; font-size:12px; text-align:center }
    @media(max-width:560px) { main{margin:22px auto}.actions{align-items:stretch;flex-direction:column}.actions button{width:100%}.hint{order:2} }
  </style>
</head>
<body>
  <main>
    <header class="brand">
      <div class="brand-mark" aria-hidden="true">☾</div>
      <div><p class="eyebrow">Kaynaklı bilgi asistanı</p><h1>Uyku Sağlığı Asistanı</h1></div>
    </header>
    <section class="card">
      <p class="intro">Uyku sağlığı sorununu sor. Asistan, 15 makalenin özet ve bulgularında arama yapar ve yanıtını ilgili kaynaklarla birlikte sunar.</p>
      <form id="question-form">
        <label for="question">Sorun nedir?</label>
        <textarea id="question" maxlength="700" placeholder="Örnek: Kafein uykuya dalma süresini etkiler mi?" required></textarea>
        <div class="actions"><span class="hint">Yanıt yalnızca bilgi tabanında bulunan kaynaklara dayanır.</span><button id="submit" type="submit">Yanıtı getir&nbsp; →</button></div>
      </form>
      <div class="examples" aria-label="Örnek sorular">
        <button class="example" type="button">Kafein uykuyu nasıl etkiler?</button>
        <button class="example" type="button">Yetişkinler için uyku süresi önerisi nedir?</button>
        <button class="example" type="button">Uyku hijyeni ne anlama gelir?</button>
      </div>
      <p id="status" role="status" aria-live="polite"></p>
      <section id="result" aria-live="polite">
        <article class="answer-card"><h2>Uyku Asistanı</h2><div id="answer"></div></article>
        <div id="sources"></div>
      </section>
    </section>
    <p class="notice">Eğitim amaçlıdır; tanı veya tedavi önerisi vermez. Süren uyku sorunları için sağlık uzmanına danış.</p>
  </main>
  <script>
    const form = document.getElementById('question-form');
    const input = document.getElementById('question');
    const button = document.getElementById('submit');
    const statusBox = document.getElementById('status');
    const resultBox = document.getElementById('result');
    const answerBox = document.getElementById('answer');
    const sourcesBox = document.getElementById('sources');
    const examples = document.querySelectorAll('.example');

    function escapeHtml(text) {
      return text.replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
    }
    function renderAnswer(text) {
      return escapeHtml(text).split(/\r?\n/).map(line => {
        const safe = line.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
        if (/^#{1,6}\s+/.test(safe)) return '<strong>' + safe.replace(/^#{1,6}\s+/, '') + '</strong>';
        return safe.replace(/^[*-]\s+/, '• ');
      }).join('<br>');
    }
    function showSources(sources) {
      sourcesBox.replaceChildren();
      if (!sources.length) return;
      const heading = document.createElement('h2');
      heading.textContent = 'Getirilen makaleler';
      heading.style.cssText = 'margin:20px 0 0;font-size:17px';
      sourcesBox.appendChild(heading);
      for (const source of sources) {
        const card = document.createElement('article');
        card.className = 'source';
        const title = document.createElement('p');
        title.className = 'source-title';
        title.textContent = `[${source.id}] ${source.citation} — ${source.title}`;
        const meta = document.createElement('div');
        meta.className = 'source-meta';
        meta.textContent = "DOI " + source.doi;
        const links = document.createElement('div');
        links.className = 'source-links';
        const doi = document.createElement('a');
        doi.href = `https://doi.org/${source.doi.split('/').map(encodeURIComponent).join('/')}`;
        doi.target = '_blank'; doi.rel = 'noopener noreferrer'; doi.textContent = 'DOI kaynağı';
        const pubmed = document.createElement('a');
        pubmed.href = `https://pubmed.ncbi.nlm.nih.gov/${encodeURIComponent(source.pmid)}/`;
        pubmed.target = '_blank'; pubmed.rel = 'noopener noreferrer'; pubmed.textContent = 'PubMed';
        links.append(doi, pubmed);
        if (source.has_pdf) {
          const pdf = document.createElement('a');
          pdf.href = `/api/source/${encodeURIComponent(source.id)}`;
          pdf.target = '_blank'; pdf.rel = 'noopener'; pdf.textContent = 'Proje PDF’sini aç';
          links.appendChild(pdf);
        }
        card.append(title, meta, links); sourcesBox.appendChild(card);
      }
    }

    for (const chip of examples) chip.addEventListener('click', () => { input.value = chip.textContent; input.focus(); });
    form.addEventListener('submit', async event => {
      event.preventDefault();
      const question = input.value.trim();
      if (!question) return;
      button.disabled = true;
      button.textContent = 'Kaynaklar aranıyor…';
      statusBox.textContent = '15 makale içinde ilgili bölümler aranıyor ve yanıt hazırlanıyor.';
      resultBox.style.display = 'none';
      try {
        const response = await fetch('/api/ask', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({question})});
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || 'Yanıt alınamadı.');
        answerBox.innerHTML = renderAnswer(data.answer);
        showSources(data.sources || []);
        resultBox.style.display = 'block';
        statusBox.textContent = data.sources?.length ? `${data.sources.length} makale · ${data.mode}` : '';
      } catch (error) {
        statusBox.textContent = `Hata: ${error.message}`;
      } finally {
        button.disabled = false;
        button.innerHTML = 'Yanıtı getir&nbsp; →';
      }
    });
  </script>
</body>
</html>"""


class AssistantHandler(BaseHTTPRequestHandler):
    server_version = "UykuAsistani/1.0"

    def _send_json(self, status: int, payload: dict[str, object]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/" or path == "/index.html":
            body = PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/health":
            self._send_json(200, {"ok": True, "article_count": len(DOCUMENTS)})
            return
        if path.startswith("/api/source/"):
            source_id = unquote(path.rsplit("/", 1)[-1])
            document = next((doc for doc in DOCUMENTS if doc["id"] == source_id), None)
            if document is None:
                self._send_json(404, {"error": "Kaynak bulunamadı."})
                return
            pdf_path = (BASE_DIR / document["source_pdf"]).resolve()
            if BASE_DIR.resolve() not in pdf_path.parents or not pdf_path.is_file():
                self._send_json(404, {"error": "Kaynak PDF proje klasöründe bulunamadı."})
                return
            try:
                body = pdf_path.read_bytes()
            except OSError:
                self._send_json(500, {"error": "Kaynak PDF okunamadı."})
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)
            return
        self._send_json(404, {"error": "Sayfa bulunamadı."})

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/ask":
            self._send_json(404, {"error": "Uç nokta bulunamadı."})
            return
        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(400, {"error": "İstek boyutu geçersiz."})
            return
        if content_length < 1 or content_length > 10_000:
            self._send_json(413, {"error": "Soru çok uzun veya boş."})
            return
        try:
            payload = json.loads(self.rfile.read(content_length).decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json(400, {"error": "İstek JSON biçiminde olmalı."})
            return
        question = payload.get("question", "") if isinstance(payload, dict) else ""
        if not isinstance(question, str) or not question.strip() or len(question) > 700:
            self._send_json(400, {"error": "Soru 1–700 karakter arasında olmalı."})
            return
        try:
            trace = {}
            answer, sources = answer_question(question.strip(), DOCUMENTS, trace)
        except RuntimeError as exc:
            self._send_json(503, {"error": str(exc)})
            return
        self._send_json(200, {
            "answer": answer,
            "mode": trace["mode"],
            "sources": [
                {
                    "id": source["id"],
                    "citation": source["citation"],
                    "title": source["title"],
                    "doi": source["doi"],
                    "pmid": source["pmid"],
                    "has_pdf": (BASE_DIR / source["source_pdf"]).is_file(),
                }
                for source in sources
            ],
        })

    def log_message(self, format: str, *args: object) -> None:
        print(f"[Web] {format % args}")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        server = ThreadingHTTPServer((HOST, PORT), AssistantHandler)
    except OSError as exc:
        print(f"Sunucu {PORT} portunda başlatılamadı: {exc}")
        print("Başka bir Uyku Asistanı penceresi açıksa kapatıp tekrar çalıştır.")
        return

    address = f"http://{HOST}:{PORT}"
    print(f"Uyku Sağlığı Asistanı hazır: {address}")
    print(f"15 makale özeti yüklendi. Ollama modeli: {MODEL_NAME}")
    print("Sunucuyu durdurmak için VS Code'da terminalde Ctrl+C yap.")
    threading.Timer(1.0, lambda: webbrowser.open(address)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nAsistan sunucusu kapatıldı.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
