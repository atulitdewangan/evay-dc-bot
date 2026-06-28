# Evay - Discord Bot

A lightweight, highly optimized personal digital assistant bot for private Discord servers. Evay balances high-density information retrieval (AI + web scraping) with automated server administration and ad-free media streaming.

## Features

### Core Commands
- **@Evay [text]** - Conversational AI with live Google Search grounding
- **/search [query]** - Web search with AI-summarized results (10s cooldown)
- **/tldr [limit]** - Channel history summarizer in 3 bullets (30s cooldown)
- **/music [song]** - Ad-free streaming with Opus audio encoding
- **/private [name]** - Create locked temporary voice channels (Mods only)
- **/inactive [days]** - List inactive users from SQLite analytics (Admins only)
- **/choose [options]** - Random decision maker

### Automated Features
- **Auto-Mod** - 5-minute timeout for 3 identical messages in a row
- **Activity Tracker** - Timestamps all user messages to SQLite
- **Auto-Disconnect** - Leaves voice after 2 mins of inactivity or empty queue
- **DB Pruning** - Removes records older than 90 days on startup

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
Create a `.env` file from `.env.example`:
```bash
cp .env.example .env
```

Edit `.env` with your credentials:
- `DISCORD_TOKEN` - Your bot token from Discord Developer Portal
- `GUILD_IDS` - Comma-separated server IDs (e.g., `123456789,987654321`)
- `GOOGLE_API_KEY` - Your Google AI API key

### 3. Install FFmpeg
Required for audio encoding:

**Windows:**
```bash
choco install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt-get install ffmpeg
```

### 4. Run the Bot
```bash
python src/main.py
```

## Project Structure

```
evay/
├── src/
│   ├── main.py              # Bot entry point
│   ├── config.py            # Configuration settings
│   ├── cogs/
│   │   ├── ai_commands.py   # /search, /tldr commands
│   │   ├── music_commands.py # /music command
│   │   ├── admin_commands.py # /private, /inactive commands
│   │   └── utility_commands.py # /choose command
│   └── utils/
│       ├── database.py       # SQLite management
│       ├── ai_engine.py      # Gemini AI & web search
│       ├── automod.py        # Spam detection
│       ├── audio.py          # Audio streaming
│       └── voice.py          # Voice channel management
├── data/                     # SQLite database (auto-created)
├── requirements.txt          # Python dependencies
├── .env.example             # Environment template
└── README.md                # This file
```

## Database Schema

### user_activity Table
```sql
CREATE TABLE user_activity (
    user_id INTEGER PRIMARY KEY,
    last_message_timestamp REAL NOT NULL,
    created_at REAL NOT NULL
);
```

Records timestamp of each user's last message. Auto-pruned after 90 days.

## Configuration Reference

Edit `src/config.py` to customize:

| Setting | Default | Purpose |
|---------|---------|---------|
| `DB_PRUNING_DAYS` | 90 | Delete records older than N days |
| `SEARCH_COOLDOWN` | 10s | Rate limit for /search |
| `TLDR_COOLDOWN` | 30s | Rate limit for /tldr |
| `AUTOMOD_MESSAGE_THRESHOLD` | 3 | Spam threshold (identical messages) |
| `AUTOMOD_TIMEOUT_DURATION` | 300s | Timeout length (5 mins) |
| `VOICE_IDLE_TIMEOUT` | 120s | Auto-disconnect delay |

## System Requirements

- **Python:** 3.10+
- **RAM:** ~50-100MB idle
- **Disk:** ~10MB + database growth (~1KB per active user/month)
- **Internet:** Required for AI, search, and music streaming
- **FFmpeg:** Required for audio processing

## Permissions Required

Enable these intents in Discord Developer Portal:
- ✅ Message Content Intent
- ✅ Guild Members Intent

Bot needs these permissions:
- Send Messages
- Embed Links
- Manage Messages (auto-mod timeout)
- Moderate Members (timeouts)
- Connect & Speak (voice)
- Manage Channels (private voice rooms)

## Troubleshooting

### Bot doesn't respond to mentions
- Check Message Content Intent is enabled
- Verify `DISCORD_TOKEN` is correct

### Audio not playing
- Ensure FFmpeg is installed and in PATH
- Check bot has `Connect` and `Speak` permissions

### Search command slow
- Google search API may be rate-limited; wait and try again
- Reduce `num_results` in `src/utils/ai_engine.py`

### Database errors
- Ensure `data/` folder exists and is writable
- Check SQLite isn't corrupted: `sqlite3 data/evay_activity.db ".tables"`

## API Limits & Costs

- **Google Gemini:** Free tier ~60 requests/min, then rate-limited
- **Google Search:** No direct cost (web scraping via `googlesearch-python`)
- **YouTube-DL:** Free; uses YouTube's public APIs
- **Discord:** Free API with rate limits

## Security Notes

- **Never commit `.env`** with real tokens
- Spam cache **never writes** message contents to disk
- Database contains only timestamps, no user data
- All API calls use HTTPS
- Bot validates permissions before admin actions

## Contributing

To extend Evay:
1. Create a new cog in `src/cogs/`
2. Use `@app_commands.command()` decorator
3. Add cooldowns with `@app_commands.checks.cooldown()`
4. Load automatically via bot's `setup_hook()`

## License

MIT License - Use freely in private servers.

## Support

For issues or questions:
1. Check logs: `python src/main.py > evay.log 2>&1`
2. Verify environment variables
3. Review Discord Developer Portal permissions

---

**Made with ❤️ for Discord automation**
