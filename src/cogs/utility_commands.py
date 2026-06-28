"""
Utility commands cog
"""
import logging
import random
import discord
from discord.ext import commands
from discord import app_commands

logger = logging.getLogger(__name__)

class UtilityCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="choose", description="Random choice maker")
    async def choose_command(self, interaction: discord.Interaction, options: str):
        """Simple randomizer to break ties or make group decisions"""
        await interaction.response.defer()
        
        try:
            # Parse options (comma-separated)
            choices = [opt.strip() for opt in options.split(",")]
            
            if len(choices) < 2:
                await interaction.followup.send("❌ Please provide at least 2 options separated by commas.")
                return
            
            selected = random.choice(choices)
            
            embed = discord.Embed(
                title="🎲 Random Choice",
                description=f"**Selected:** {selected}",
                color=discord.Color.random()
            )
            embed.add_field(name="Options", value=", ".join(choices), inline=False)
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            logger.error(f"Choose command failed: {e}")
            await interaction.followup.send("❌ Failed to make a choice.")

async def setup(bot):
    await bot.add_cog(UtilityCog(bot))
