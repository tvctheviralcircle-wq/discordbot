"""Listen (no polling) for new Discord messages in the two Circl channels via the gateway.
Exits 0 as soon as a message from anyone but the bot arrives, so the session is woken only then.
Exits 2 if the connection keeps failing. The bot token is read from the plugin .env and never printed.
usage: python3 scripts/circl_listen.py"""
import json, os, sys, time, threading
import websocket
CHANNELS = {"1579961848596533248", "1579961668643848283"}
BOT = "1565126862714175620"
tok = dict(l.strip().split("=", 1) for l in open(os.path.expanduser("~/.claude/channels/discord/.env")) if "=" in l)["DISCORD_BOT_TOKEN"]
INTENTS = (1 << 0) | (1 << 9) | (1 << 10) | (1 << 11) | (1 << 15)  # guilds, guild messages, guild message reactions, typing, message content

QUIET = 8  # seconds of silence required after a message before waking the session

def looks_complete(text):
    t = (text or "").strip()
    if not t: return True  # attachment / sticker only
    if t[-1] in ".?!)\"'" or ord(t[-1]) > 0x2000: return True  # ends with punctuation or an emoji
    return len(t) > 160  # long enough to be a full thought

def settle(ws):
    ws.settimeout(QUIET)
    while True:
        try:
            ev = json.loads(ws.recv())
        except Exception:
            return
        d = ev.get("d") or {}
        if ev.get("t") == "MESSAGE_CREATE" and d.get("channel_id") in CHANNELS and d["author"]["id"] != BOT:
            print(f"  + more: id {d['id']}", flush=True)
        elif ev.get("t") == "TYPING_START" and d.get("channel_id") in CHANNELS and d.get("user_id") != BOT:
            print(f"  ... {d.get('user_id')} is typing", flush=True)  # resets the quiet timer

def run():
    ws = websocket.create_connection("wss://gateway.discord.gg/?v=10&encoding=json", timeout=90)
    hello = json.loads(ws.recv()); iv = hello["d"]["heartbeat_interval"] / 1000
    seq = [None]; stop = threading.Event()
    def beat():
        while not stop.wait(iv):
            try: ws.send(json.dumps({"op": 1, "d": seq[0]}))
            except Exception: return
    threading.Thread(target=beat, daemon=True).start()
    ws.send(json.dumps({"op": 2, "d": {"token": tok, "intents": INTENTS,
        "properties": {"os": "linux", "browser": "circl", "device": "circl"}}}))
    try:
        while True:
            ev = json.loads(ws.recv())
            if ev.get("s"): seq[0] = ev["s"]
            if ev.get("op") in (7, 9): return
            if ev.get("t") == "MESSAGE_REACTION_ADD":
                d = ev["d"]
                if d.get("channel_id") in CHANNELS and d.get("user_id") != BOT and d["emoji"].get("name") in ("👍", "👍🏻", "👍🏼", "👍🏽", "👍🏾", "👍🏿"):
                    print(f"THUMBS UP by {d['user_id']} on message {d['message_id']} in {d['channel_id']}", flush=True); sys.exit(0)
            if ev.get("t") == "MESSAGE_CREATE":
                d = ev["d"]
                if d.get("channel_id") in CHANNELS and d["author"]["id"] != BOT:
                    print(f"NEW MESSAGE in {d['channel_id']} id {d['id']}", flush=True)
                    if not looks_complete(d.get("content", "")):
                        settle(ws)  # looks unfinished: wait until the sender has been quiet for QUIET seconds
                    sys.exit(0)
    finally:
        stop.set()
        try: ws.close()
        except Exception: pass

fails = 0
while True:
    try: run(); fails = 0
    except SystemExit: raise
    except Exception as e:
        fails += 1; print("listener error:", type(e).__name__, flush=True)
        if fails >= 5: sys.exit(2)
    time.sleep(3)
