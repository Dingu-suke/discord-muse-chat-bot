#!/usr/bin/env python3
"""Small helper for the agent side: read/send Discord messages via REST.

Usage:
  discord_bot.py me
  discord_bot.py messages <channel_id> [after_id]
  discord_bot.py send <channel_id> "<text>"

Token comes from the DISCORD_TOKEN_MEDJED environment variable.
"""
import json
import os
import sys
import urllib.request

TOKEN = os.environ["DISCORD_TOKEN_MEDJED"]
API = "https://discord.com/api/v10"


def call(method, path, body=None):
    req = urllib.request.Request(
        API + path,
        method=method,
        data=json.dumps(body).encode() if body else None,
        headers={
            "Authorization": f"Bot {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "discord-muse-chat-bot",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        data = r.read()
        return json.loads(data) if data else None


def main():
    cmd = sys.argv[1]
    if cmd == "me":
        print(json.dumps(call("GET", "/users/@me"), ensure_ascii=False))
    elif cmd == "messages":
        ch = sys.argv[2]
        after = sys.argv[3] if len(sys.argv) > 3 else None
        q = f"?after={after}&limit=50" if after else "?limit=20"
        for m in sorted(call("GET", f"/channels/{ch}/messages{q}") or [],
                        key=lambda x: int(x["id"])):
            print(m["id"], m["author"]["username"], m.get("content", ""))
    elif cmd == "send":
        ch, text = sys.argv[2], sys.argv[3]
        m = call("POST", f"/channels/{ch}/messages", {"content": text})
        print(m["id"])


if __name__ == "__main__":
    main()
