#!/usr/bin/env bash
# Supervisor: keep the poller alive and log restarts.
# Usage: DISCORD_TOKEN_MEDJED=... DISCORD_CHANNEL_ID=... ./run-poller.sh
cd "$(dirname "$0")"
while true; do
  python3 poller.py >> poller.log 2>&1
  echo "$(date '+%F %T') poller exited rc=$?; restart in 3s" >> poller.log
  sleep 3
done
