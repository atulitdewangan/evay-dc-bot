"""
AI and search command cog
"""
import logging
import discord
from discord.ext import commands
from discord import app_commands
from src.utils.ai_engine import AIEngine, SearchEngine

logger = logging.getLogger(__name__)

class AICog(commands.Cog):
    def __init__(self, bot, ai_engine: AIEngine):
        self.bot = bot
        self.ai_engine = ai_engine
        self.search_engine = SearchEngine()
    
    @app_commands.command(name="search", description="Search the web and get AI-summarized results")
    @app_commands.checks.cooldown(1, 10.0)  # 10 second cooldown
    async def search_command(self, interaction: discord.Interaction, query: str):
        """Search web and return AI-summarized 1-paragraph result with links"""
        await interaction.response.defer()
        
        try:
            results, urls = self.search_engine.search_web(query, num_results=5)
            
            if not results:
                await interaction.followup.send("❌ No search results found.")
                return
            
            # Generate AI summary
            results_text = "\n".join(results)
            summary = await self.ai_engine.chat_with_context(
                f"Summarize these search results about '{query}' in one paragraph:\n\n{results_text}"
            )
            
            # Format response with links
            links_text = "\n".join([f"🔗 {url}" for url in urls[:3]])
            
            embed = discord.Embed(
                title=f"🔍 Search Results: {query}",
                description=summary,
                color=discord.Color.blue()
            )
            embed.add_field(name="Top Links", value=links_text, inline=False)
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            logger.error(f"Search command failed: {e}")
            await interaction.followup.send("❌ Search failed. Please try again.")
    
    @app_commands.command(name="tldr", description="Summarize recent channel messages")
    @app_commands.checks.cooldown(1, 30.0)  # 30 second cooldown
    async def tldr_command(self, interaction: discord.Interaction, limit: int = 20):
        """Read recent channel history and output 3-bullet objective summary"""
        await interaction.response.defer()
        
        try:
            # Fetch recent messages
            messages = []
            async for message in interaction.channel.history(limit=min(limit, 100)):
                if not message.author.bot:
                    messages.append(f"{message.author.name}: {message.content}")
            
            if not messages:
                await interaction.followup.send("No recent messages to summarize.")
                return
            
            messages_text = "\n".join(reversed(messages))
            
            # Generate summary
            summary = await self.ai_engine.summarize_text(messages_text, bullet_count=3)
            
            embed = discord.Embed(
                title="📋 Channel Summary (TL;DR)",
                description=summary,
                color=discord.Color.green()
            )
            embed.set_footer(text=f"Summarized from {len(messages)} recent messages")
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            logger.error(f"TLDR command failed: {e}")
            await interaction.followup.send("❌ Failed to summarize channel.")

async def setup(bot):
    ai_engine = AIEngine(bot.google_api_key)
    await bot.add_cog(AICog(bot, ai_engine))
