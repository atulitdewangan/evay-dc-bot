"""
Administrator commands cog
"""
import logging
import discord
from discord.ext import commands
from discord import app_commands
from src.utils.database import DatabaseManager
from src.utils.voice import VoiceChannelManager

logger = logging.getLogger(__name__)

class AdminCog(commands.Cog):
    def __init__(self, bot, db_manager: DatabaseManager):
        self.bot = bot
        self.db_manager = db_manager
        self.voice_manager = VoiceChannelManager()
    
    @app_commands.command(name="inactive", description="List inactive users")
    @app_commands.checks.has_permissions(administrator=True)
    async def inactive_command(self, interaction: discord.Interaction, days: int = 90):
        """Cross-reference SQLite DB to list users who haven't spoken in X days"""
        await interaction.response.defer()
        
        try:
            inactive_users = self.db_manager.get_inactive_users(days)
            
            if not inactive_users:
                await interaction.followup.send(f"✅ No inactive users found (last {days} days).")
                return
            
            # Build user info
            user_info = []
            for user_id, timestamp in inactive_users[:50]:  # Limit to 50
                user = self.bot.get_user(user_id)
                username = user.name if user else f"Unknown ({user_id})"
                user_info.append(f"• {username}")
            
            embed = discord.Embed(
                title=f"😴 Inactive Users (>{days} days)",
                description="\n".join(user_info),
                color=discord.Color.orange()
            )
            embed.set_footer(text=f"Total: {len(inactive_users)} users")
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            logger.error(f"Inactive command failed: {e}")
            await interaction.followup.send("❌ Failed to retrieve inactive users.")
    
    @app_commands.command(name="private", description="Create a private voice channel")
    @app_commands.checks.has_permissions(moderate_members=True)
    async def private_command(self, interaction: discord.Interaction, name: str = "Private Voice"):
        """Spawn a locked, temporary voice channel for creator and mods"""
        await interaction.response.defer()
        
        try:
            # Get moderators (users with manage_messages permission)
            guild = interaction.guild
            members = guild.members if guild.members is not None else []
            mods = [member for member in members
                   if member.guild_permissions.manage_messages and not member.bot]
            
            if not mods:
                await interaction.followup.send(
                    "⚠️ Unable to resolve moderator members. "
                    "Ensure the Members Intent is enabled in the Discord developer portal."
                )
                return
            
            # Create private channel
            channel = await self.voice_manager.create_private_channel(
                guild=guild,
                creator=interaction.user,
                mods=mods,
                channel_name=name
            )
            
            if channel:
                await interaction.followup.send(
                    f"✅ Created private voice channel: {channel.mention}\n"
                    f"Access: {interaction.user.mention} + {len(mods)} moderators"
                )
            else:
                await interaction.followup.send("❌ Failed to create private channel.")
            
        except Exception as e:
            logger.error(f"Private command failed: {e}")
            await interaction.followup.send("❌ Failed to create private channel.")

async def setup(bot):
    from src.utils.database import DatabaseManager
    db_manager = DatabaseManager()
    await bot.add_cog(AdminCog(bot, db_manager))
