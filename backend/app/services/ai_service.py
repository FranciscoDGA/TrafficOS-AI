import httpx
import json
import logging
from typing import Dict, Optional
from app.core.config import settings

logger = logging.getLogger(__name__)


class AIService:
    """LLM integration (Claude primary, Gemini fallback)"""

    def __init__(self):
        self.claude_key = settings.claude_api_key
        self.gemini_key = settings.gemini_api_key
        self.claude_model = settings.claude_model

    async def analyze_search_intent(self, keyword: str) -> Dict:
        """
        Analyze search intent using Claude

        Returns: {
            "intent": "informational|commercial|transactional",
            "confidence": 0.95,
            "reasoning": "..."
        }
        """
        prompt = f"""
Analyze the search intent for this keyword: "{keyword}"

Classify as:
- informational: user seeking knowledge/information
- commercial: user researching products/services
- transactional: user ready to buy/convert

Respond with JSON:
{{
    "intent": "...",
    "confidence": 0.0-1.0,
    "reasoning": "brief explanation"
}}
"""

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": self.claude_key,
                        "anthropic-version": "2023-06-01"
                    },
                    json={
                        "model": self.claude_model,
                        "max_tokens": 500,
                        "messages": [
                            {"role": "user", "content": prompt}
                        ]
                    },
                    timeout=30
                )

                data = response.json()
                content = data["content"][0]["text"]

                # Parse JSON from response
                import re
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())

                return {
                    "intent": "commercial",
                    "confidence": 0.5,
                    "reasoning": "Unable to parse"
                }

        except Exception as e:
            logger.error(f"Error analyzing intent: {e}")
            # Fallback to simple heuristics
            if any(word in keyword.lower() for word in ["como", "tutorial", "guia"]):
                intent = "informational"
            elif any(word in keyword.lower() for word in ["comprar", "preço", "melhor"]):
                intent = "commercial"
            else:
                intent = "transactional"

            return {
                "intent": intent,
                "confidence": 0.3,
                "reasoning": "Fallback heuristics"
            }

    async def analyze_pain_level(self, keyword: str, niche: str) -> Dict:
        """
        Evaluate how urgent/painful the problem is

        Returns: {
            "pain_score": 0-100,
            "urgency": "low|medium|high",
            "emotional_drivers": [...]
        }
        """
        prompt = f"""
For the keyword "{keyword}" in the "{niche}" niche:

Rate how urgent/painful this problem is for the user (0-100).
- 0: curiosity only
- 50: moderate interest
- 100: desperate need

Respond with JSON:
{{
    "pain_score": 0-100,
    "urgency": "low|medium|high",
    "emotional_drivers": ["fear", "shame", "desire", ...]
}}
"""

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": self.claude_key,
                        "anthropic-version": "2023-06-01"
                    },
                    json={
                        "model": self.claude_model,
                        "max_tokens": 500,
                        "messages": [
                            {"role": "user", "content": prompt}
                        ]
                    },
                    timeout=30
                )

                data = response.json()
                content = data["content"][0]["text"]

                import re
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())

                return {
                    "pain_score": 50,
                    "urgency": "medium",
                    "emotional_drivers": []
                }

        except Exception as e:
            logger.error(f"Error analyzing pain: {e}")
            return {
                "pain_score": 50,
                "urgency": "medium",
                "emotional_drivers": []
            }

    async def generate_seo_strategy(self, keyword: str, intent: str, product: str) -> Dict:
        """
        Generate recommended content strategy

        Returns: {
            "title": "recommended title",
            "content_type": "pillar|cluster|cornerstone",
            "cta": "recommended call-to-action",
            "cluster_keywords": [...],
            "monetization": "affiliate|product|ads"
        }
        """
        prompt = f"""
Create an SEO strategy for: "{keyword}"

Context:
- Product: {product}
- Intent: {intent}

Respond with JSON:
{{
    "title": "SEO-optimized title (60 chars max)",
    "content_type": "pillar|cluster|cornerstone",
    "cta": "call-to-action",
    "cluster_keywords": ["related1", "related2"],
    "monetization": "affiliate|product|ads"
}}
"""

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": self.claude_key,
                        "anthropic-version": "2023-06-01"
                    },
                    json={
                        "model": self.claude_model,
                        "max_tokens": 500,
                        "messages": [
                            {"role": "user", "content": prompt}
                        ]
                    },
                    timeout=30
                )

                data = response.json()
                content = data["content"][0]["text"]

                import re
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())

                return {
                    "title": keyword,
                    "content_type": "cluster",
                    "cta": "Learn more",
                    "cluster_keywords": [],
                    "monetization": "affiliate"
                }

        except Exception as e:
            logger.error(f"Error generating strategy: {e}")
            return {
                "title": keyword,
                "content_type": "cluster",
                "cta": "Learn more",
                "cluster_keywords": [],
                "monetization": "affiliate"
            }
