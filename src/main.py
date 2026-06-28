"""
Evay - Discord Bot
A lightweight, highly optimized personal digital assistant for Discord servers
"""
import logging
import os
import sys
from datetime import timedelta
from pathlib import Path
from typing import Optional

import discord
from discord.ext import commands

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import (
    DISCORD_TOKEN, GOOGLE_API_KEY, GUILD_IDS, LOG_LEVEL,
    DATABASE_PATH, DB_PRUNING_DAYS,
    ENABLE_MESSAGE_CONTENT_INTENT, ENABLE_MEMBER_INTENT
)
from src.utils.database import DatabaseManager
from src.utils.automod import AutoModCache

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Bot intents
intents = discord.Intents.default()
intents.message_content = ENABLE_MESSAGE_CONTENT_INTENT
intents.members = ENABLE_MEMBER_INTENT

# Note: message_content and members are privileged intents.
# Enable them in the Discord developer portal and set the corresponding
# environment variables only if the application has those intents approved.

class EvayBot(commands.Bot):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.google_api_key = GOOGLE_API_KEY
        self.db_manager = DatabaseManager(DATABASE_PATH)
        self.automod_cache = AutoModCache()
        self.synced = False
    
    async def setup_hook(self):
        """Setup hook for loading cogs"""
        # Load all cogs
        cogs_path = Path(__file__).parent / "cogs"
        for cog_file in cogs_path.glob("*.py"):
            if cog_file.name.startswith("_"):
                continue
            
            cog_name = f"src.cogs.{cog_file.stem}"
            try:
                await self.load_extension(cog_name)
                logger.info(f"Loaded cog: {cog_name}")
            except Exception as e:
                logger.error(f"Failed to load cog {cog_name}: {e}")
    
    async def on_ready(self):
        """Called when bot is ready"""
        logger.info(f"Logged in as {self.user}")
        
        # Sync commands
        if not self.synced:
            try:
                synced = await self.tree.sync()
                logger.info(f"Synced {len(synced)} command(s)")
                self.synced = True
            except Exception as e:
                logger.error(f"Failed to sync commands: {e}")
        
        # Prune old database records
        try:
            deleted = self.db_manager.prune_old_records(DB_PRUNING_DAYS)
            logger.info(f"Database pruning complete. Deleted {deleted} old records.")
        except Exception as e:
            logger.error(f"Database pruning failed: {e}")
        
        logger.info(f"Bot is ready! Listening to {len(self.guilds)} server(s)")
    
    async def on_message(self, message: discord.Message):
        """Handle incoming messages"""
        if message.author.bot:
            return
        
        # Auto-moderation: spam detection
        is_spam = self.automod_cache.add_message(message.author.id, message.content)
        
        if is_spam and not self.automod_cache.is_user_timed_out(message.author.id):
            try:
                # `timeout` expects a datetime; use UTC now + 5 minutes
                await message.author.timeout(
                    discord.utils.utcnow() + timedelta(minutes=5),
                    reason="Auto-mod: Spam detected (3 identical messages)"
                )
                self.automod_cache.timeout_user(message.author.id, duration_seconds=300)
                
                await message.channel.send(
                    f"⚠️ {message.author.mention} has been timed out for spam (5 mins).",
                    delete_after=10
                )
            except Exception as e:
                logger.error(f"Failed to timeout user: {e}")
        
        # Activity tracking
        try:
            self.db_manager.log_user_activity(message.author.id)
        except Exception as e:
            logger.error(f"Failed to log user activity: {e}")
        
        # Conversational AI: @mention the bot
        if self.user in message.mentions:
            async with message.channel.typing():
                try:
                    from src.utils.ai_engine import AIEngine
                    ai_engine = AIEngine(self.google_api_key)
                    
                    # Remove bot mention from message
                    user_message = message.content.replace(f"<@{self.user.id}>", "").strip()
                    
                    response = await ai_engine.chat_with_context(user_message)
                    
                    # Split response if it's too long
                    if len(response) > 2000:
                        for chunk in [response[i:i+2000] for i in range(0, len(response), 2000)]:
                            await message.reply(chunk)
                    else:
                        await message.reply(response)
                
                except Exception as e:
                    logger.error(f"AI response failed: {e}")
                    await message.reply("I encountered an error processing your message.")
        
        # Process commands
        await self.process_commands(message)

def main():
    """Main entry point"""
    if not DISCORD_TOKEN:
        logger.error("DISCORD_TOKEN not set in environment variables!")
        sys.exit(1)
    
    if not GOOGLE_API_KEY:
        logger.error("GOOGLE_API_KEY not set in environment variables!")
        sys.exit(1)
    
    # Create bot instance
    bot = EvayBot(
        command_prefix="!",
        intents=intents,
        help_command=None
    )
    
    # Run bot
    try:
        bot.run(DISCORD_TOKEN)
    except Exception as e:
        logger.error(f"Failed to run bot: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
