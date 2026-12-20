import requests, time 
import threading, os
from flask import Flask
app = Flask(__name__)
@app.route('/')
def home():
    return "Bot is alive!"
def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
threading.Thread(target=run_flask, daemon=True).start()


TOKEN = "9140685793:AAEalCSShgDU9IrRZFj7a_e3b_c9VqeSsOM"
CHAT_ID = 6476565886
FOOTBALL_API_KEY = "1657a2c6645d41d1968c1bb9b87e594e"

BASE = "https://api.football-data.org/v4"
HEADERS = {"X-Auth-Token": FOOTBALL_API_KEY}
TELEGRAM_URL = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
GET_UPDATES_URL = f"https://api.telegram.org/bot{TOKEN}/getUpdates"

def send(msg):
    try:
        requests.post(TELEGRAM_URL, data={"chat_id": CHAT_ID, "text": msg, "parse_mode": "HTML"}, timeout=15)
    except Exception as e:
        print("Send error:", e)

COMPETITIONS = "PL,PD,SA,BL1,FL1,CL"
print("Bot started - watching all teams...")
send("✅ <b>All-Teams Alert Bot don start!</b>\n\nI go send you LIVE goals + results for PL, La Liga, Serie A, Bundesliga, Ligue 1 & Champions League.")

seen_goals = {}
seen_finished = set()
last_update_id = 0

while True:
    try:
        try:
            u = requests.get(GET_UPDATES_URL, params={"offset": last_update_id+1, "timeout": 5}, timeout=10)
            if u.status_code == 200:
                for upd in u.json().get("result", []):
                    last_update_id = upd["update_id"]
                    msg = upd.get("message", {})
                    text = msg.get("text", "")
                    if text == "/start":
                        send("👋 <b>Welcome!</b>\n\nBot don connect ✅\nI go send you LIVE goals + Full Time results for all big teams.\n\nNo need press anything again, just wait for alerts.")
        except Exception as e:
            print("Update check error:", e)

        r = requests.get(f"{BASE}/matches?competitions={COMPETITIONS}&status=LIVE", headers=HEADERS, timeout=20)
        if r.status_code == 200:
            for m in r.json().get("matches", []):
                mid = m["id"]
                home = m["homeTeam"]["shortName"] or m["homeTeam"]["name"]
                away = m["awayTeam"]["shortName"] or m["awayTeam"]["name"]
                hs = m["score"]["fullTime"]["home"] or 0
                aws = m["score"]["fullTime"]["away"] or 0
                minute = m.get("minute")
                key = f"{mid}-{hs}-{aws}"
                if key not in seen_goals and (hs + aws) > 0:
                    if mid not in seen_goals or seen_goals[mid] != key:
                        send(f"⚽ <b>GOAL!</b> {minute}'\n\n<b>{home} {hs} - {aws} {away}</b>\n{m['competition']['name']}")
                    seen_goals[mid] = key
                if mid not in seen_goals:
                    seen_goals[mid] = key

        r2 = requests.get(f"{BASE}/matches?competitions={COMPETITIONS}&status=FINISHED&dateFrom={time.strftime('%Y-%m-%d')}&dateTo={time.strftime('%Y-%m-%d')}", headers=HEADERS, timeout=20)
        if r2.status_code == 200:
            for m in r2.json().get("matches", []):
                mid = m["id"]
                if mid not in seen_finished:
                    home = m["homeTeam"]["shortName"] or m["homeTeam"]["name"]
                    away = m["awayTeam"]["shortName"] or m["awayTeam"]["name"]
                    hs = m["score"]["fullTime"]["home"]
                    aws = m["score"]["fullTime"]["away"]
                    send(f"🏁 <b>FULL TIME</b>\n\n<b>{home} {hs} - {aws} {away}</b>\n{m['competition']['name']}")
                    seen_finished.add(mid)
    except Exception as e:
        print("Error:", e)
    time.sleep(60)
