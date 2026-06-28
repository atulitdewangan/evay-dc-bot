"""
AI and search engine module for Evay
"""
import logging
from typing import Optional, Tuple
import google.generativeai as genai
from googlesearch import search

logger = logging.getLogger(__name__)

class AIEngine:
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-2.5-flash")
    
    async def chat_with_context(self, user_message: str, search_results: Optional[list] = None) -> str:
        """
        Generate a response using Gemini with optional search context
        """
        try:
            context = ""
            if search_results:
                context = "\n\nRecent search results:\n"
                for idx, result in enumerate(search_results[:5], 1):
                    context += f"{idx}. {result}\n"
            
            prompt = f"{user_message}{context}"
            
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=500
                )
            )
            
            return response.text
        except Exception as e:
            logger.error(f"AI generation failed: {e}")
            return "I encountered an error processing your request. Please try again."
    
    async def summarize_text(self, text: str, bullet_count: int = 3) -> str:
        """
        Summarize text into bullet points
        """
        try:
            prompt = f"Summarize the following text in exactly {bullet_count} concise bullet points:\n\n{text}"
            
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.5,
                    max_output_tokens=300
                )
            )
            
            return response.text
        except Exception as e:
            logger.error(f"Summarization failed: {e}")
            return "Could not summarize the provided text."

class SearchEngine:
    @staticmethod
    def search_web(query: str, num_results: int = 5) -> Tuple[list, list]:
        """
        Perform a web search and return results and URLs
        """
        try:
            results = []
            urls = []
            
            for idx, url in enumerate(search(query, num_results=num_results), 1):
                results.append(f"{idx}. {url}")
                urls.append(url)
            
            return results, urls
        except Exception as e:
            logger.error(f"Web search failed: {e}")
            return [], []
