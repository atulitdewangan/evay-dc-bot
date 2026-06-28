"""
Music streaming command cog
"""
import logging
import discord
from discord.ext import commands
from discord import app_commands
from src.utils.audio import AudioManager

logger = logging.getLogger(__name__)

class MusicCog(commands.Cog):
    def __init__(self, bot, audio_manager: AudioManager):
        self.bot = bot
        self.audio_manager = audio_manager
    
    @app_commands.command(name="music", description="Stream a song directly to your voice channel")
    async def music_command(self, interaction: discord.Interaction, song: str):
        """Stream ad-free Opus audio directly into the user's voice channel"""
        await interaction.response.defer()
        
        try:
            # Check if user is in a voice channel
            if not interaction.user.voice or not interaction.user.voice.channel:
                await interaction.followup.send("❌ You must be in a voice channel to use this command.")
                return
            
            voice_channel = interaction.user.voice.channel
            
            # Try to connect to voice channel
            voice_client = interaction.guild.voice_client
            if not voice_client:
                voice_client = await voice_channel.connect()
            elif voice_client.channel != voice_channel:
                await voice_client.move_to(voice_channel)
            
            await interaction.followup.send(f"🎵 Searching for '{song}'...")
            
            # Search and get URL
            url = await self.audio_manager.search_and_get_url(song)
            if not url:
                await interaction.followup.send("❌ Could not find the song. Try a different search term.")
                return
            
            # Play audio
            success = await self.audio_manager.play_audio(voice_client, url)
            if success:
                await interaction.followup.send(f"▶️ Now playing: **{song}**")
            else:
                await interaction.followup.send("❌ Failed to play audio.")
            
        except Exception as e:
            logger.error(f"Music command failed: {e}")
            await interaction.followup.send("❌ Music playback failed.")

async def setup(bot):
    audio_manager = AudioManager()
    await bot.add_cog(MusicCog(bot, audio_manager))
