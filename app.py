"""Aplikasi Web Asisten QA Hukum Indonesia berbasis Ollama (asisten-hukum)."""

import json
import os
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
import requests

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL_NAME = os.environ.get("OLLAMA_MODEL", "asisten-hukum")
PORT = int(os.environ.get("APP_PORT", "8000"))

HTML_PAGE = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Asisten QA Hukum Indonesia - UAS Advanced NLP</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #0f172a;
      color: #e2e8f0;
      display: flex;
      justify-content: center;
      min-height: 100vh;
      padding: 24px 16px;
    }
    .container {
      width: 100%;
      max-width: 820px;
      display: flex;
      flex-direction: column;
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 14px;
      overflow: hidden;
      height: calc(100vh - 48px);
    }
    header {
      padding: 16px 20px;
      background: #0f172a;
      border-bottom: 1px solid #334155;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }
    header h1 { font-size: 1.05rem; font-weight: 600; color: #f8fafc; }
    header p { font-size: 0.8rem; color: #94a3b8; margin-top: 2px; }
    .badge {
      font-size: 0.75rem;
      padding: 4px 10px;
      border-radius: 999px;
      background: #1e3a8a;
      color: #bfdbfe;
      white-space: nowrap;
    }
    .examples {
      padding: 10px 20px;
      background: #162032;
      border-bottom: 1px solid #334155;
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
    }
    .examples span { font-size: 0.75rem; color: #94a3b8; }
    .chip {
      font-size: 0.75rem;
      padding: 5px 10px;
      border-radius: 8px;
      background: #334155;
      color: #e2e8f0;
      border: none;
      cursor: pointer;
    }
    .chip:hover { background: #475569; }
    #chat {
      flex: 1;
      overflow-y: auto;
      padding: 20px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .msg {
      max-width: 82%;
      padding: 12px 15px;
      border-radius: 12px;
      line-height: 1.5;
      font-size: 0.92rem;
      white-space: pre-wrap;
    }
    .user { align-self: flex-end; background: #2563eb; color: #fff; }
    .bot { align-self: flex-start; background: #0f172a; border: 1px solid #334155; }
    .meta { font-size: 0.72rem; color: #94a3b8; margin-top: 6px; }
    form {
      display: flex;
      gap: 10px;
      padding: 14px 20px;
      background: #0f172a;
      border-top: 1px solid #334155;
    }
    input {
      flex: 1;
      padding: 11px 14px;
      border-radius: 10px;
      border: 1px solid #334155;
      background: #1e293b;
      color: #f8fafc;
      font-size: 0.92rem;
      outline: none;
    }
    input:focus { border-color: #3b82f6; }
    button[type="submit"] {
      padding: 11px 18px;
      border-radius: 10px;
      border: none;
      background: #2563eb;
      color: #fff;
      font-weight: 600;
      cursor: pointer;
    }
    button[type="submit"]:disabled { opacity: 0.5; cursor: not-allowed; }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>Asisten QA Hukum Indonesia</h1>
        <p>YUDI SAEFUL RIZAL (251012000151) &middot; Qwen2.5-1.5B + QLoRA (GGUF Q4_K_M)</p>
      </div>
      <div class="badge" id="status">Model: asisten-hukum</div>
    </header>
    <div class="examples">
      <span>Contoh:</span>
      <button class="chip" onclick="useEx(this)">Apa syarat sahnya perjanjian menurut KUHPerdata?</button>
      <button class="chip" onclick="useEx(this)">Bolehkah karyawan dilarang pulang karena belum capai target?</button>
      <button class="chip" onclick="useEx(this)">Apa yang dimaksud buyback saham?</button>
    </div>
    <div id="chat">
      <div class="msg bot">Halo! Saya adalah Asisten QA Domain Hukum Indonesia yang dijalankan melalui Ollama (<code>asisten-hukum</code>). Silakan ajukan pertanyaan seputar hukum Indonesia.</div>
    </div>
    <form id="form">
      <input id="q" type="text" placeholder="Tulis pertanyaan hukum Anda di sini..." autocomplete="off" required />
      <button type="submit" id="btn">Kirim</button>
    </form>
  </div>
  <script>
    const chat = document.getElementById('chat');
    const form = document.getElementById('form');
    const input = document.getElementById('q');
    const btn = document.getElementById('btn');

    function useEx(el) {
      input.value = el.textContent;
      input.focus();
    }

    function addMsg(text, cls, meta = '') {
      const div = document.createElement('div');
      div.className = 'msg ' + cls;
      div.textContent = text;
      if (meta) {
        const m = document.createElement('div');
        m.className = 'meta';
        m.textContent = meta;
        div.appendChild(m);
      }
      chat.appendChild(div);
      chat.scrollTop = chat.scrollHeight;
    }

    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const q = input.value.trim();
      if (!q) return;
      addMsg(q, 'user');
      input.value = '';
      btn.disabled = true;
      try {
        const res = await fetch('/api/ask', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ question: q })
        });
        const data = await res.json();
        if (data.error) {
          addMsg('Error: ' + data.error, 'bot');
        } else {
          addMsg(data.answer, 'bot', `Latensi: ${data.latency}s | Kecepatan: ${data.tps} tok/s`);
        }
      } catch (err) {
        addMsg('Gagal menghubungi server lokal: ' + err.message, 'bot');
      } finally {
        btn.disabled = false;
        input.focus();
      }
    });
  </script>
</body>
</html>
"""


class QAHandler(BaseHTTPRequestHandler):
    """HTTP handler untuk antarmuka web dan proxy API Ollama."""

    def _send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self._send_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/api/ask":
            self._send_json(404, {"error": "Not found"})
            return
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        try:
            q = json.loads(raw).get("question", "").strip()
        except Exception:
            self._send_json(400, {"error": "Payload JSON tidak valid"})
            return
        if not q:
            self._send_json(400, {"error": "Pertanyaan tidak boleh kosong"})
            return

        t0 = time.time()
        try:
            resp = requests.post(
                f"{OLLAMA_URL}/api/generate",
                json={"model": MODEL_NAME, "prompt": q, "stream": False},
                timeout=120,
            )
            resp.raise_for_status()
            data = resp.json()
            lat = round(time.time() - t0, 2)
            eval_dur = max(1e-6, data.get("eval_duration", 1) / 1e9)
            tps = round(data.get("eval_count", 0) / eval_dur, 2)
            self._send_json(200, {
                "answer": data.get("response", "").strip(),
                "latency": lat,
                "tps": tps,
            })
        except requests.exceptions.ConnectionError:
            self._send_json(503, {
                "error": f"Ollama belum aktif di {OLLAMA_URL}. Jalankan `ollama serve` dan pastikan model `{MODEL_NAME}` sudah dibuat."
            })
        except Exception as exc:
            self._send_json(500, {"error": str(exc)})


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), QAHandler)
    print(f"Asisten QA Hukum Indonesia berjalan di http://localhost:{PORT} (Ollama: {OLLAMA_URL}, Model: {MODEL_NAME})")
    server.serve_forever()
