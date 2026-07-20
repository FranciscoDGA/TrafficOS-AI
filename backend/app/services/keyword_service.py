import httpx
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class KeywordService:
    """Extract keywords from various sources"""

    def __init__(self, tavily_key: str, google_key: str = None):
        self.tavily_key = tavily_key
        self.google_key = google_key

    async def search_google_related(self, keyword: str) -> List[str]:
        """
        Use Tavily to find related Google searches
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.tavily.com/search",
                    json={
                        "api_key": self.tavily_key,
                        "query": f"{keyword} related searches",
                        "include_answer": False
                    },
                    timeout=30
                )
                data = response.json()

                # Extract related keywords from results
                keywords = []
                for result in data.get("results", []):
                    # Parse related searches from content
                    if "related" in result.get("content", "").lower():
                        keywords.append(result["title"])

                return keywords[:10]  # Top 10

        except Exception as e:
            logger.error(f"Error searching Google: {e}")
            return []

    async def search_youtube_keywords(self, niche: str) -> List[Dict]:
        """
        Find YouTube search suggestions for niche
        """
        # YouTube Autocomplete API simulation
        suggestions = [
            f"{niche} tutorial",
            f"como {niche}",
            f"{niche} para iniciantes",
            f"melhor {niche}",
            f"{niche} passo a passo",
        ]
        return [{"keyword": s, "source": "youtube"} for s in suggestions]

    async def search_reddit_discussions(self, niche: str) -> List[Dict]:
        """
        Find Reddit discussions (structure prepared)

        TODO: Integrate with Reddit API:
        - PRAW library
        - Search r/all for niche
        - Extract from posts/comments
        - Analyze upvotes (engagement)
        """
        # Placeholder
        return []

    async def extract_keywords(self, niche: str, product: str) -> List[Dict]:
        """
        Main orchestrator: find keywords from all sources
        """
        keywords = []

        # Google + Tavily
        google_keywords = await self.search_google_related(f"{niche} {product}")
        keywords.extend([{"keyword": k, "source": "google"} for k in google_keywords])

        # YouTube
        yt_keywords = await self.search_youtube_keywords(niche)
        keywords.extend(yt_keywords)

        # Reddit (TODO)
        # reddit_keywords = await self.search_reddit_discussions(niche)
        # keywords.extend(reddit_keywords)

        return keywords
