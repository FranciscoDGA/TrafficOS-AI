import logging
from typing import List, Dict
from app.services.ai_service import AIService

logger = logging.getLogger(__name__)


class AnalystAgent:
    """
    ETAPA 2: ANALYST AGENT

    Responsabilidade: Analisar cada oportunidade

    Avalia:
    1. Search Intent (informational/commercial/transactional)
    2. Pain Level (0-100)
    3. Monetization Potential (0-100)
    """

    def __init__(self, ai_service: AIService):
        self.ai_service = ai_service

    async def analyze(self, keywords: List[Dict], niche: str) -> List[Dict]:
        """
        Analisar cada keyword
        """
        logger.info(f"Analyst Agent analisando {len(keywords)} keywords")

        results = []
        for kw in keywords:
            keyword = kw["keyword"]

            # Analyze intent
            intent_analysis = await self.ai_service.analyze_search_intent(keyword)

            # Analyze pain
            pain_analysis = await self.ai_service.analyze_pain_level(keyword, niche)

            # Estimate monetization (0-100)
            money_score = self._estimate_monetization(keyword)

            results.append({
                "keyword": keyword,
                "source": kw.get("source", "unknown"),
                "intent": intent_analysis.get("intent"),
                "pain_score": pain_analysis.get("pain_score", 50),
                "money_score": money_score
            })

        logger.info(f"Analyst completou análise de {len(results)} keywords")
        return results

    @staticmethod
    def _estimate_monetization(keyword: str) -> int:
        """
        Simple monetization heuristic

        In production: would analyze:
        - CPC data
        - Affiliate products available
        - SaaS tools for solution
        - Ad networks (Google Ads)
        """
        money_indicators = {
            "comprar": 90,
            "preço": 85,
            "produto": 75,
            "serviço": 70,
            "tutorial": 40,
            "guia": 50,
            "como": 30
        }

        for indicator, score in money_indicators.items():
            if indicator in keyword.lower():
                return score

        return 60  # Default neutral
