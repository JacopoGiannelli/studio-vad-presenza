"""Ponte web app -> Shimmer Live (marcatori via TCP).

Il browser non puo' aprire connessioni TCP: la web app (sempre, salvo ?shimmer=0 nell'indirizzo) chiama questo
ponte in HTTP su 127.0.0.1:4100 e il ponte manda subito una riga alla porta TCP del marcatore corrispondente
di Shimmer Live (4001 rest start, 4002 rest end, 4003 experiment start, 4004 experiment end, ...).
Shimmer Live deve avere la registrazione in corso e "Accept keypoints from other programs (TCP)" attivo.

Ogni marcatore finisce in ponte_log.csv con: l'istante preso dalla web app (lo stesso usato per il foglio
"comparse"), l'istante di arrivo al ponte e la risposta di Shimmer Live ("OK <nome> <unix ns>"),
cosi' si vede se i tempi coincidono.

Uso:  python ponte_shimmer.py            (porta HTTP 4100, Shimmer Live su 127.0.0.1)
"""
import csv, json, os, socket, sys, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

HTTP_PORT = 4100
HOST = "127.0.0.1"
PORTE = {"rest start": 4001, "rest end": 4002, "experiment start": 4003, "experiment end": 4004,
         "task start": 4005, "task end": 4006, "discard": 4007}
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ponte_log.csv")


def manda(nome):
    port = PORTE[nome]
    with socket.create_connection((HOST, port), timeout=2) as s:
        s.sendall(b"\n")
        s.settimeout(2)
        return s.recv(256).decode("utf-8", "replace").strip()


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path)
        if u.path != "/kp":
            self.send_response(404); self.end_headers(); return
        q = parse_qs(u.query)
        nome = (q.get("n") or [""])[0]
        t_web = (q.get("t") or [""])[0]
        arrivo_ns = time.time_ns()
        try:
            if nome not in PORTE:
                raise ValueError("marcatore sconosciuto")
            risposta = manda(nome)
        except Exception as e:  # noqa: BLE001
            risposta = f"ERRORE {e}"
        nuovo = not os.path.exists(LOG)
        with open(LOG, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if nuovo:
                w.writerow(["marcatore", "porta", "istante_web_app", "arrivo_ponte", "risposta_shimmer"])
            try:
                from datetime import datetime
                t_ms = int(datetime.fromisoformat(t_web.replace('Z', '+00:00')).timestamp() * 1000)
            except ValueError:
                t_ms = t_web
            w.writerow([nome, PORTE.get(nome, ""), t_ms, arrivo_ns // 1_000_000, risposta])
        print(f"{nome:17s} web={t_web}  ->  {risposta}", flush=True)
        shimmer_ms = ""
        try:
            shimmer_ms = str(int(risposta.split()[-1]) // 1_000_000)   # "OK <nome> <unix ns>" -> ms
        except (ValueError, IndexError):
            pass
        corpo = json.dumps({"risposta": risposta, "shimmer_unix_ms": shimmer_ms}).encode()
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _cors(self):
        # la pagina (https) deve poter leggere la risposta del ponte locale
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")

    def do_OPTIONS(self):
        self.send_response(204); self._cors()
        self.send_header("Access-Control-Allow-Methods", "GET")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers()

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"Ponte in ascolto su http://{HOST}:{HTTP_PORT}  (log: {LOG})")
    HTTPServer((HOST, HTTP_PORT), H).serve_forever()
