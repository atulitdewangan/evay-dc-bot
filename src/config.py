"""
Configuration module for Evay Discord Bot
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Discord Configuration
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_IDS = [int(gid.strip()) for gid in os.getenv("GUILD_IDS", "").split(",") if gid.strip()]

# Google AI Configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Bot Settings
BOT_PREFIX = os.getenv("BOT_PREFIX", "!")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Database
DATABASE_PATH = "data/evay_activity.db"
DB_PRUNING_DAYS = 90

# Cooldowns (in seconds)
SEARCH_COOLDOWN = 10
TLDR_COOLDOWN = 30

# Auto-Mod Settings
AUTOMOD_MESSAGE_THRESHOLD = 3  # 3 identical messages trigger timeout
AUTOMOD_TIMEOUT_DURATION = 300  # 5 minutes in seconds
AUTOMOD_CACHE_LIMIT = 4  # Max messages per user in spam cache

# Intent Settings
ENABLE_MESSAGE_CONTENT_INTENT = os.getenv("ENABLE_MESSAGE_CONTENT_INTENT", "false").lower() in ("1", "true", "yes")
ENABLE_MEMBER_INTENT = os.getenv("ENABLE_MEMBER_INTENT", "false").lower() in ("1", "true", "yes")

# Audio Settings
VOICE_IDLE_TIMEOUT = 120  # 2 minutes in seconds before auto-disconnect
