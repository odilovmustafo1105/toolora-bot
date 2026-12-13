# -*- coding: utf-8 -*-
"""
Toolora bot — /start ga rasm + salom xabari yuboradi (faqat stdlib, kutubxona kerak emas).
Render uchun: health-server (PORT) + self-ping (har 9 daqiqa o'z manziliga) — uxlab qolmaydi.

Ishga tushirish (Windows PowerShell):
  $env:BOT_TOKEN = "BotFather bergan token"
  $env:SITE_URL  = "https://sizning-manzil.netlify.app"
  python bot.py

Token va SITE_URL ni kodga yozmang — faqat env orqali bering!
"""
import json
import os
import threading
import time
import urllib.parse
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

TOKEN = os.environ.get("BOT_TOKEN", "").strip()
SITE_URL = os.environ.get("SITE_URL", "https://toolora.netlify.app").strip()
API = "https://api.telegram.org/bot" + TOKEN

BASE_DIR = Path(__file__).resolve().parent


def _find_logo():
    env = os.environ.get("LOGO_PATH", "").strip()
    if env:
        p = Path(env)
        return p if p.is_absolute() else BASE_DIR / p
    for name in ("logo.jpg", "logo.png", "logo.jpeg", "logo.webp"):
        p = BASE_DIR / name
        if p.exists():
            return p
    return BASE_DIR / "logo.png"


LOGO = str(_find_logo())


def api_post(method, data):
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(API + "/" + method, data=body)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def api_send_photo(chat_id, photo_path, caption, reply_markup):
    boundary = "Toolora" + uuid.uuid4().hex
    parts = []

    def field(name, value):
        parts.append(
            ("--" + boundary + "\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n" % name + value + "\r\n").encode()
        )

    field("chat_id", str(chat_id))
    field("caption", caption)
    field("parse_mode", "HTML")
    field("reply_markup", json.dumps(reply_markup, ensure_ascii=False))
    with open(photo_path, "rb") as f:
        file_bytes = f.read()
    if file_bytes[:2] == b"\xff\xd8":
        ctype, fname = "image/jpeg", "logo.jpg"
    elif file_bytes[:4] == b"\x89PNG":
        ctype, fname = "image/png", "logo.png"
    elif file_bytes[:4] == b"RIFF":
        ctype, fname = "image/webp", "logo.webp"
    elif file_bytes[:3] == b"GIF":
        ctype, fname = "image/gif", "logo.gif"
    else:
        ctype, fname = "image/png", "logo.png"
    parts.append(
        (
            "--" + boundary + "\r\n"
            'Content-Disposition: form-data; name="photo"; filename="%s"\r\n' % fname
            + "Content-Type: " + ctype + "\r\n\r\n"
        ).encode()
        + file_bytes
        + b"\r\n"
    )
    parts.append(("--" + boundary + "--\r\n").encode())
    body = b"".join(parts)
    req = urllib.request.Request(
        API + "/sendPhoto",
        data=body,
        headers={"Content-Type": "multipart/form-data; boundary=" + boundary},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def welcome_text(name):
    return (
        "👋 Hello, <b>%s</b>!\n\n"
        "🧰 I'm <b>Toolora</b>, your free toolbox assistant.\n\n"
        "Free tools inside:\n"
        "💱 Currency rates · 🔳 QR codes · 🖼️ Image compressor\n"
        "💰 Percentage · 💳 Loan calculator · ⏱️ Timer\n\n"
        "👇 Tap the button below to start:"
    ) % name


def open_markup():
    return {"inline_keyboard": [[{"text": "🧰 Open Toolora", "web_app": {"url": SITE_URL}}]]}


def send_welcome(chat_id, first_name):
    markup = open_markup()
    caption = welcome_text(first_name)
    try:
        if os.path.exists(LOGO):
            api_send_photo(chat_id, LOGO, caption, markup)
        else:
            api_post("sendMessage", {"chat_id": chat_id, "text": caption, "parse_mode": "HTML", "reply_markup": json.dumps(markup)})
    except Exception as e:
        print("send_welcome xato:", e)
        try:
            api_post("sendMessage", {"chat_id": chat_id, "text": caption, "parse_mode": "HTML", "reply_markup": json.dumps(markup)})
        except Exception as e2:
            print("sendMessage xato:", e2)


def start_health_server():
    """Render kabi hostinglar uchun: PORT da 200 javob beradigan kichik server."""
    try:
        port = int(os.environ.get("PORT", "8000"))

        class H(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"Toolora bot OK")

            def log_message(self, *args):
                pass

        def run():
            HTTPServer(("0.0.0.0", port), H).serve_forever()

        threading.Thread(target=run, daemon=True).start()
        print("Health server PORT", port, "da yoqildi")
    except Exception as e:
        print("Health server ochilmadi (mahalliy rejimda bo'lishi mumkin):", e)


def self_ping_loop():
    """Har 9 daqiqada o'z manziliga so'rov — Render bepul rejimi uxlab qolmasligi uchun."""
    url = os.environ.get("RENDER_EXTERNAL_URL") or os.environ.get("SELF_URL", "")
    if not url:
        print("Self-ping: manzil yo'q (mahalliy rejim) — o'chirildi")
        return
    print("Self-ping yoqildi:", url)
    while True:
        time.sleep(540)
        try:
            urllib.request.urlopen(url, timeout=10)
        except Exception:
            pass


def main():
    if not TOKEN:
        raise SystemExit("BOT_TOKEN env berilmagan! Masalan: $env:BOT_TOKEN='...'; python bot.py")
    print("Toolora bot ishga tushdi. SITE_URL =", SITE_URL)
    start_health_server()
    threading.Thread(target=self_ping_loop, daemon=True).start()
    offset = 0
    while True:
        try:
            qs = urllib.parse.urlencode({"timeout": 30, "offset": offset})
            with urllib.request.urlopen(API + "/getUpdates?" + qs, timeout=40) as r:
                data = json.load(r)
            for upd in data.get("result", []):
                offset = upd["update_id"] + 1
                msg = upd.get("message")
                if not msg:
                    continue
                chat_id = msg["chat"]["id"]
                text = (msg.get("text") or "").strip()
                name = msg.get("from", {}).get("first_name", "do'stim")
                if text.startswith("/start") or text.startswith("/help"):
                    print("START:", chat_id, name)
                    send_welcome(chat_id, name)
                else:
                    api_post("sendMessage", {
                        "chat_id": chat_id,
                        "text": "🧰 Tap the button below to open Toolora:",
                        "reply_markup": json.dumps(open_markup()),
                    })
        except Exception as e:
            print("Polling xato:", e)
            time.sleep(3)


if __name__ == "__main__":
    main()
