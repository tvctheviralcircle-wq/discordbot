#!/usr/bin/env bash
# Upload a draft to R2 (bucket tvc-drafts) through the Cloudflare API and print its public link.
# The Cloudflare API token is injected by the cloud proxy ("TVC Video Editor" environment network secret).
# usage: bash video-editor/r2_upload.sh /path/to/draft.mp4 [object-key]
set -euo pipefail
f="$1"; key="${2:-drafts/$(date -u +%Y-%m-%d)/$(basename "$f")}"
size_mb=$(( $(stat -c %s "$f") / 1048576 ))
if [ "$size_mb" -ge 95 ]; then echo "Too big for one API upload (${size_mb} MB). Re-encode the draft smaller first." >&2; exit 2; fi
ct=$(case "${f##*.}" in mp4|m4v) echo video/mp4;; mov) echo video/quicktime;; png) echo image/png;; jpg|jpeg) echo image/jpeg;; *) echo application/octet-stream;; esac)
enc=$(python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$key")
resp=$(curl -sS -X PUT "https://api.cloudflare.com/client/v4/accounts/4145fa758824de39938b2abee4367a70/r2/buckets/tvc-drafts/objects/$enc" \
  -H "Authorization: Bearer proxy-injected" -H "Content-Type: $ct" --data-binary @"$f")
echo "$resp" | python3 -c 'import sys,json; d=json.load(sys.stdin); sys.exit(0 if d.get("success") else (print(d, file=sys.stderr) or 1))'
url="https://pub-fecfdb21ee31405a910a6e12f3c01d36.r2.dev/$enc"
code=$(curl -s -o /dev/null -w '%{http_code}' -I "$url")
[ "$code" = 200 ] || { echo "Uploaded, but the public link answered $code: $url" >&2; exit 3; }
echo "$url"
