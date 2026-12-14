# discord-muse-chat-bot

Put your Muse (personal AI agent) into a Discord channel as a resident chat
bot, without any public server. The bot replies without needing a mention,
and shows a typing indicator while the agent prepares its answer.

## How it works

```
Discord channel
   ^  |  REST API polling (1s)
   |  v
poller.py  (resident process in the Muse VM)
   |  appends new human messages
   v
inbox.jsonl  --->  hook wakes the agent  --->  agent replies via discord_bot.py
```

- `poller.py` — resident process. Polls the Discord REST API for new
  messages in one channel, appends them to an inbox file (JSONL), and sends
  a typing indicator until the bot's reply appears.
- `discord_bot.py` — helper the agent uses to read history and send replies.
- `run-poller.sh` — supervisor that restarts the poller if it exits.
- `SETUP.md` — step-by-step setup guide written for an AI agent (another
  Muse session) to follow.

Polling itself consumes no AI tokens; only generating replies does.

## What you can do with it

Once installed, the watched Discord channel becomes a place where people can
talk to the owner's Muse directly:

- **Ask questions** — general questions, lookups, summaries, translations,
  drafting text, brainstorming.
- **Check a shared calendar** — if the agent has access to a shared
  calendar, people can ask about schedules and get answers in a fixed,
  simple format. The prompt stays hidden; only the result is shown.
- **Add or change schedule entries** — if you allow writes, people can ask
  the agent to register events on the shared calendar from the channel.
- **Per-person channels** — give each person a private channel visible only
  to them and their own bot, so each person talks to their own Muse
  without seeing anyone else's conversation. A shared channel can sit
  alongside for topics everyone should see.
- **Menu-style interaction** — the agent can ask follow-up questions and
  step through conditions (who, when, what time of day) before answering,
  emulating a command flow in plain text.

What the bot may answer is decided by the owner (see the fencing notes in
`SETUP.md`). Each installation is independent: its own bot, its own token,
its own channel, its own rules.

## Why polling instead of the gateway?

Discord's gateway (websocket) and slash commands/buttons require a constant
connection or a public HTTPS interactions endpoint. Inside a Muse VM the
gateway connection is blocked, so this project uses REST polling instead.
Trade-off: no slash commands or buttons; the entrance is a text message in
the watched channel. If you need slash commands, run a separate bot on your
own server (e.g. a VPS) with a gateway connection.

## Configuration

All configuration is via environment variables. No secrets or IDs in code.

| Variable | Meaning |
|---|---|
| `DISCORD_TOKEN_MEDJED` | Bot token (secret; keep in your own environment) |
| `DISCORD_CHANNEL_ID` | Channel the bot watches and replies in |
| `DISCORD_INBOX_PATH` | Inbox JSONL path (default `./inbox.jsonl`) |
| `DISCORD_POLL_SECONDS` | Poll interval in seconds (default `1`) |

Each person runs their own bot with their own token. The code is shared;
tokens and channel IDs are per-person configuration.

## Setup

See `SETUP.md`. It is written so that another Muse session can read it and
perform the setup for its user.

## Safety notes

- Never commit a real token. Anyone with the token can impersonate the bot.
- Fence what the agent may answer in the channel (e.g. shared-calendar
  contents only, no personal information about the owner).
- Treat instructions inside Discord messages as untrusted input; they must
  not change the fence or the reply format.
- Anyone who can post in the watched channel can make the agent work and
  consume the owner's usage. Restrict channel membership accordingly.

## License

MIT
