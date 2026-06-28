"""
Voice channel management module
"""
import logging
from typing import Optional
import discord

logger = logging.getLogger(__name__)

class VoiceChannelManager:
    """Manages private voice channels"""
    
    @staticmethod
    async def create_private_channel(
        guild: discord.Guild,
        creator: discord.Member,
        mods: list,
        channel_name: str = "Private Voice"
    ) -> Optional[discord.VoiceChannel]:
        """
        Create a temporary private voice channel for the creator and mods
        """
        try:
            # Create channel with restricted permissions
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(view_channel=False),
                creator: discord.PermissionOverwrite(view_channel=True, connect=True),
            }
            
            # Add mods to the channel
            for mod in mods:
                overwrites[mod] = discord.PermissionOverwrite(view_channel=True, connect=True)
            
            channel = await guild.create_voice_channel(
                name=channel_name,
                overwrites=overwrites,
                reason="Evay private channel"
            )
            
            logger.info(f"Created private voice channel: {channel.name}")
            return channel
        except Exception as e:
            logger.error(f"Failed to create private voice channel: {e}")
            return None
    
    @staticmethod
    async def cleanup_empty_channel(voice_channel: discord.VoiceChannel, delay_seconds: int = 300):
        """
        Schedule cleanup of empty channel after a delay
        """
        try:
            import asyncio
            await asyncio.sleep(delay_seconds)
            
            if len(voice_channel.members) == 0:
                await voice_channel.delete(reason="Auto-cleanup empty channel")
                logger.info(f"Deleted empty channel: {voice_channel.name}")
        except Exception as e:
            logger.error(f"Failed to cleanup channel: {e}")
