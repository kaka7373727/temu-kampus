"""TemuKampus web: a small server (Python standard library only) that serves index.html
and a JSON API, using the same database.py + logic.py as the tkinter app.

Run: python server.py   (opens http://localhost:8000 automatically)
"""
import json
import threading
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from config import FMT, THEME as T
from database import connect
from logic import campus_email, matches, validate_report

PORT = 8000
HERE = Path(__file__).resolve().parent
INDEX = next((p for p in (HERE / "static" / "index.html", HERE / "index.html") if p.exists()), HERE / "index.html")


def report_json(r):
    # The "answer" column (verification answer) is deliberately never sent to the browser.
    return dict(id=r["id"], type=r["type"], name=r["item_name"], cat=r["category"], bld=r["building"],
                desc=r["description"] or "", q=r["question"] or "", sp=r["safe_point"] or "",
                time=r["time"], by=r["reporter"], status=r["status"])


def theme_css():
    """Web colors come from config.THEME, so desktop and web share one place."""
    h = T["primary"].lstrip("#")
    glow = "rgba(%d,%d,%d,.28)" % tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    v = dict(bg="background", surface="surface", alt="surface_alt", side="sidebar", ink="foreground", muted="muted",
             line="border", field="field", pri="primary", pri2="primary_hover", sel="selected",
             mint="mint", coral="coral", gold="gold")
    body = "color-scheme:dark;" + "".join(f"--{k}:{T[n]};" for k, n in v.items()) + f"--glow:{glow}"
    return ('@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){' + body + '}}'
            ':root[data-theme="dark"]{' + body + '}')


def notify(conn, email, message):
    conn.execute("INSERT INTO notifications(email,message,time) VALUES(?,?,?)",
                 (email, message, datetime.now().strftime(FMT)))


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(data)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def do_OPTIONS(self):
        self.send(204, b"", "text/plain")

    def do_GET(self):
        url = urlparse(self.path)
        if url.path in ("/", "/index.html"):
            return self.send(200, INDEX.read_bytes(), "text/html")
        if url.path == "/theme.css":
            return self.send(200, theme_css().encode(), "text/css")
        conn = connect()
        try:
            if url.path == "/api/reports":
                rows = conn.execute("SELECT * FROM reports ORDER BY id").fetchall()
                return self.send(200, [report_json(r) for r in rows])
            if url.path == "/api/notifications":
                email = parse_qs(url.query).get("email", [""])[0]
                rows = conn.execute("SELECT * FROM notifications WHERE email=? ORDER BY id DESC", (email,)).fetchall()
                return self.send(200, [dict(msg=r["message"], time=r["time"], read=r["is_read"]) for r in rows])
            self.send(404, {"error": "Not found"})
        finally:
            conn.close()

    def do_POST(self):
        path, conn = urlparse(self.path).path, connect()
        try:
            data = self.body()
            if path == "/api/reports":
                return self.create_report(conn, data)
            if path.startswith("/api/reports/") and path.endswith("/claim"):
                return self.claim(conn, path.split("/")[3], data.get("email", ""))
            if path == "/api/notifications/read":
                conn.execute("UPDATE notifications SET is_read=1 WHERE email=?", (data.get("email", ""),))
                conn.commit()
                return self.send(200, {"ok": True})
            self.send(404, {"error": "Not found"})
        except (ValueError, KeyError) as e:
            self.send(400, {"error": str(e)})
        except Exception as e:
            self.send(500, {"error": f"Server error: {e}"})
        finally:
            conn.close()

    def create_report(self, conn, d):
        if not campus_email(d.get("by", "")):
            raise ValueError("Use a campus email ending in .ac.id")
        kind, name = d["type"], d["name"]
        validate_report(kind, name, d.get("q", ""), d.get("a", ""), d.get("sp", ""))
        now = datetime.now().strftime(FMT)
        cur = conn.execute(
            "INSERT INTO reports(type,item_name,category,building,description,question,answer,safe_point,time,reporter)"
            " VALUES(?,?,?,?,?,?,?,?,?,?)",
            (kind, name.strip(), d["cat"], d["bld"], d.get("desc", ""), d.get("q", ""), d.get("a", ""),
             d.get("sp", ""), now, d["by"].strip().lower()))
        new = conn.execute("SELECT * FROM reports WHERE id=?", (cur.lastrowid,)).fetchone()
        for other in conn.execute("SELECT * FROM reports WHERE id<>?", (new["id"],)).fetchall():
            if matches(new, other):
                notify(conn, new["reporter"], f'Possible match: "{new["item_name"]}" with "{other["item_name"]}" at {other["building"]}')
                notify(conn, other["reporter"], f'Possible match: "{other["item_name"]}" with "{new["item_name"]}" at {new["building"]}')
        conn.commit()
        self.send(200, report_json(new))

    def claim(self, conn, rid, email):
        r = conn.execute("SELECT * FROM reports WHERE id=? AND status='active'", (rid,)).fetchone()
        if not r or r["reporter"] == email:
            raise ValueError("This item cannot be claimed")
        conn.execute("UPDATE reports SET status='claimed' WHERE id=?", (rid,))
        notify(conn, r["reporter"], f'{email} claimed "{r["item_name"]}"')
        conn.commit()
        self.send(200, {"ok": True})

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    connect().close()  # make sure the tables exist
    url = f"http://localhost:{PORT}"
    print(f"TemuKampus web running at {url}  (Ctrl+C to stop)")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
