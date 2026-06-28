"""
Audio streaming and management module
"""
import logging
import os
import subprocess
from typing import Optional
import discord
import yt_dlp

logger = logging.getLogger(__name__)

class AudioManager:
    """Manages audio streaming and playback"""
    
    def __init__(self):
        self.queue = {}  # {guild_id: [song_urls]}
        self.current_track = {}  # {guild_id: current_url}
        self.idle_timers = {}  # {guild_id: idle_start_time}
    
    async def search_and_get_url(self, query: str) -> Optional[str]:
        """
        Search for a song using yt-dlp and return the URL
        """
        try:
            ydl_opts = {
                'format': 'bestaudio/best',
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(f"ytsearch:{query}", download=False)
                if info and 'entries' in info:
                    return info['entries'][0]['url']
        except Exception as e:
            logger.error(f"Audio search failed for query '{query}': {e}")
        
        return None
    
    async def play_audio(self, voice_client: discord.VoiceClient, url: str) -> bool:
        """
        Play audio from URL using FFmpeg with Opus encoding
        """
        try:
            if voice_client.is_playing():
                voice_client.stop()
            
            ffmpeg_options = {
                'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
                'options': '-vn -acodec libopus -ar 48000 -ac 2'
            }
            
            audio_source = discord.FFmpegPCMAudio(url, **ffmpeg_options)
            voice_client.play(audio_source, after=lambda e: logger.error(f'Player error: {e}') if e else None)
            
            return True
        except Exception as e:
            logger.error(f"Failed to play audio: {e}")
            return False
    
    async def auto_disconnect_check(self, voice_client: discord.VoiceClient, timeout_seconds: int = 120) -> bool:
        """
        Check if bot should auto-disconnect from voice channel
        Returns True if disconnected, False otherwise
        """
        try:
            # If not playing and queue is empty
            if not voice_client.is_playing() and not self.queue.get(voice_client.guild.id, []):
                # Count non-bot users in channel
                non_bot_users = sum(1 for member in voice_client.channel.members if not member.bot)
                
                # If bot is alone, disconnect
                if non_bot_users == 0:
                    await voice_client.disconnect()
                    logger.info(f"Auto-disconnected from {voice_client.guild.name}")
                    return True
        except Exception as e:
            logger.error(f"Auto-disconnect check failed: {e}")
        
        return False
    
    def clear_queue(self, guild_id: int):
        """Clear the music queue for a guild"""
        if guild_id in self.queue:
            del self.queue[guild_id]
        if guild_id in self.current_track:
            del self.current_track[guild_id]
