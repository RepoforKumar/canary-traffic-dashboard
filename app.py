import os
import threading
import time

import requests
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)

PETCLINIC_URL = os.getenv(
    "PETCLINIC_URL",
    "http://spring-petclinic.default.svc.cluster.local/",
)
POLL_INTERVAL_SECONDS = float(os.getenv("POLL_INTERVAL_SECONDS", "0.5"))
REQUEST_TIMEOUT_SECONDS = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "5"))
CANARY_MARKER = os.getenv("CANARY_MARKER", "CANARY VERSION: V2")

stats = {"v1": 0, "v2": 0, "failed": 0}
stats_lock = threading.Lock()

PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Istio Canary Traffic Monitor</title>
  <style>
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; background: #0f172a; color: #e5e7eb;
           font-family: Arial, sans-serif; display: flex; justify-content: center; }
    main { width: min(900px, 94vw); padding: 42px 16px; text-align: center; }
    h1 { color: #60a5fa; font-size: clamp(1.5rem, 4vw, 2rem); margin: 0 0 10px; }
    .subtitle { color: #cbd5e1; font-size: 14px; margin-bottom: 30px; }
    .cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
    .card { background: #1e293b; border-radius: 12px; padding: 24px 12px; }
    .card h2 { font-size: 15px; margin: 0 0 12px; }
    .value { font-size: 34px; font-weight: 700; }
    .percent { color: #cbd5e1; font-size: 13px; margin-top: 8px; }
    .bar { display: flex; height: 16px; margin: 26px 8px 12px; overflow: hidden;
           border-radius: 20px; background: #334155; }
    #v1bar { background: #16a34a; width: 0; transition: width .3s; }
    #v2bar { background: #f59e0b; width: 0; transition: width .3s; }
    .total { color: #cbd5e1; font-size: 13px; }
    .error { color: #fca5a5; font-size: 12px; margin-top: 18px; }
    @media (max-width: 520px) {
      .cards { grid-template-columns: 1fr; }
      .card { padding: 18px; }
    }
  </style>
</head>
<body>
<main>
  <h1>Istio Canary Traffic Monitor</h1>
  <div class="subtitle">Live traffic distribution · Refreshing every 2 seconds</div>
  <section class="cards">
    <article class="card"><h2>Stable v1</h2><div class="value" id="v1">0</div><div class="percent" id="v1p">0.0%</div></article>
    <article class="card"><h2>Canary v2</h2><div class="value" id="v2">0</div><div class="percent" id="v2p">0.0%</div></article>
    <article class="card"><h2>Failed</h2><div class="value" id="failed">0</div><div class="percent">&nbsp;</div></article>
  </section>
  <div class="bar"><div id="v1bar"></div><div id="v2bar"></div></div>
  <div class="total" id="total">Successful requests: 0</div>
  <div class="error" id="error"></div>
</main>
<script>
async function refreshStats() {
  try {
    const response = await fetch('/stats', {cache: 'no-store'});
    if (!response.ok) throw new Error('HTTP ' + response.status);
    const s = await response.json();
    const total = s.v1 + s.v2;
    const p1 = total ? s.v1 / total * 100 : 0;
    const p2 = total ? s.v2 / total * 100 : 0;
    document.getElementById('v1').textContent = s.v1;
    document.getElementById('v2').textContent = s.v2;
    document.getElementById('failed').textContent = s.failed;
    document.getElementById('v1p').textContent = p1.toFixed(1) + '%';
    document.getElementById('v2p').textContent = p2.toFixed(1) + '%';
    document.getElementById('v1bar').style.width = p1 + '%';
    document.getElementById('v2bar').style.width = p2 + '%';
    document.getElementById('total').textContent = 'Successful requests: ' + total;
    document.getElementById('error').textContent = '';
  } catch (e) {
    document.getElementById('error').textContent = 'Unable to refresh statistics: ' + e.message;
  }
}
refreshStats();
setInterval(refreshStats, 2000);
</script>
</body>
</html>
"""


def generate_traffic():
    session = requests.Session()
    while True:
        try:
            response = session.get(PETCLINIC_URL, timeout=REQUEST_TIMEOUT_SECONDS)
            response.raise_for_status()
            with stats_lock:
                if CANARY_MARKER in response.text:
                    stats["v2"] += 1
                else:
                    stats["v1"] += 1
        except requests.RequestException:
            with stats_lock:
                stats["failed"] += 1
        except Exception:
            with stats_lock:
                stats["failed"] += 1
        time.sleep(POLL_INTERVAL_SECONDS)


@app.get("/")
def dashboard():
    return render_template_string(PAGE)


@app.get("/stats")
def get_stats():
    with stats_lock:
        snapshot = dict(stats)
    return jsonify(snapshot)


@app.get("/healthz")
def healthz():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    threading.Thread(target=generate_traffic, daemon=True, name="traffic-generator").start()
    app.run(host="0.0.0.0", port=8080, threaded=True)
