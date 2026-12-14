#!/usr/bin/env python3
"""Resident poller: watch one Discord channel via REST API and append new
human messages to an inbox file (JSONL). Sends a typing indicator while
waiting for the bot's reply.

Configuration is via environment variables only; no secrets in code.
  DISCORD_TOKEN_MEDJED   bot token (required)
  DISCORD_CHANNEL_ID     channel to watch (required)
  DISCORD_INBOX_PATH     inbox JSONL path (default: ./inbox.jsonl)
  DISCORD_POLL_SECONDS   poll interval seconds (default: 1)
"""
import json
import os
import time
import urllib.request

TOKEN = os.environ["DISCORD_TOKEN_MEDJED"]
CHANNEL = os.environ["DISCORD_CHANNEL_ID"]
INBOX = os.environ.get("DISCORD_INBOX_PATH", "./inbox.jsonl")
POLL = float(os.environ.get("DISCORD_POLL_SECONDS", "1"))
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
    me = call("GET", "/users/@me")
    bot_id = me["id"]
    msgs = call("GET", f"/channels/{CHANNEL}/messages?limit=1")
    last = msgs[0]["id"] if msgs else "0"
    print(f"poller start after={last}", flush=True)
    typing_until = 0
    while True:
        try:
            msgs = call("GET", f"/channels/{CHANNEL}/messages?after={last}&limit=50")
            for m in sorted(msgs or [], key=lambda x: int(x["id"])):
                last = m["id"]
                if m["author"]["id"] == bot_id or m["author"].get("bot"):
                    typing_until = 0
                    continue
                with open(INBOX, "a", encoding="utf-8") as f:
                    f.write(json.dumps({
                        "id": m["id"],
                        "author": m["author"]["username"],
                        "content": m.get("content", ""),
                        "timestamp": m["timestamp"],
                    }, ensure_ascii=False) + "\n")
                print(f"inbox {m['id']}", flush=True)
                typing_until = time.time() + 90
                call("POST", f"/channels/{CHANNEL}/typing")
            if typing_until and time.time() < typing_until:
                # typing indicator expires in ~10s; refresh every 7s
                if int(time.time()) % 7 == 0:
                    call("POST", f"/channels/{CHANNEL}/typing")
        except Exception as e:
            print(f"error: {e}", flush=True)
            time.sleep(5)
        time.sleep(POLL)


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        import traceback
        traceback.print_exc()
        raise
