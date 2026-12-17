"""Post one message as the Pharmlitalia bot when the Discord plugin is disconnected.
usage: [REPLY_TO=<msg_id>] python3 scripts/discord_post.py <channel_id> <text-file> [image ...]   -> prints the message id
Only the Pharmlitalia and Circl testing channels are allowed. The token is read from the plugin's .env and never printed."""
import json, os, sys, subprocess
ALLOWED = {"1532483951007105240", "1533830710937256087", "1534655536602026164", "1533831170108952596", "1550255413558116492",
           "1579961668643848283", "1579961848596533248"}  # Pharmlitalia + Circl testing (eComTikZon)
ch, textfile, files = sys.argv[1], sys.argv[2], sys.argv[3:]
assert ch in ALLOWED, "not a Pharmlitalia channel"
tok = dict(l.strip().split("=", 1) for l in open(os.path.expanduser("~/.claude/channels/discord/.env")) if "=" in l)["DISCORD_BOT_TOKEN"]
payload = {"content": open(textfile, encoding="utf-8").read(), "allowed_mentions": {"parse": ["everyone", "users", "roles"]}}
if os.environ.get("REPLY_TO"): payload["message_reference"] = {"message_id": os.environ["REPLY_TO"], "fail_if_not_exists": False}
cfg = f'header = "Authorization: Bot {tok}"\n'
cmd = ["curl", "-sS", "-K", "-", "-X", "POST", f"https://discord.com/api/v10/channels/{ch}/messages", "--form-string", "payload_json=" + json.dumps(payload)]
for i, f in enumerate(files): cmd += ["-F", f"files[{i}]=@{f}"]
out = subprocess.run(cmd, input=cfg, capture_output=True, text=True).stdout
r = json.loads(out); print(r.get("id") or ("ERROR " + json.dumps(r)[:300]))
