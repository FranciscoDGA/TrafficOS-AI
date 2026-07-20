import logging
from typing import List, Dict
from app.services.keyword_service import KeywordService

logger = logging.getLogger(__name__)


class ScoutAgent:
    """
    ETAPA 1: SCOUT AGENT

    Responsabilidade: Encontrar oportunidades

    Executa:
    - Pesquisa Google
    - Sugestões YouTube
    - Discussões Reddit
    - Análise de tendências
    """

    def __init__(self, keyword_service: KeywordService):
        self.keyword_service = keyword_service

    async def scout(self, niche: str, product: str) -> List[Dict]:
        """
        Executar scouting completo

        Retorna: [
            {
                "keyword": "...",
                "source": "google|youtube|reddit",
                "frequency": "alta|média|baixa"
            }
        ]
        """
        logger.info(f"Scout Agent iniciando para {niche} - {product}")

        # Extract keywords from all sources
        keywords = await self.keyword_service.extract_keywords(niche, product)

        # Enrich with frequency estimation
        enriched = []
        for kw in keywords:
            enriched.append({
                **kw,
                "frequency": self._estimate_frequency(kw["keyword"])
            })

        logger.info(f"Scout encontrou {len(enriched)} keywords")
        return enriched

    @staticmethod
    def _estimate_frequency(keyword: str) -> str:
        """Simple frequency heuristic"""
        # In real scenario, would use Google Trends API
        if any(word in keyword.lower() for word in ["como", "tutorial", "guia"]):
            return "alta"
        elif any(word in keyword.lower() for word in ["melhor", "comparar"]):
            return "média"
        else:
            return "baixa"
