import logging
from typing import List, Dict
from app.services.ai_service import AIService
from app.services.scoring_service import ScoringService

logger = logging.getLogger(__name__)


class SEOAgent:
    """
    ETAPA 3: SEO STRATEGIST AGENT

    Responsabilidade: Criar estratégia

    Gera:
    - Título recomendado
    - Tipo de conteúdo
    - Cluster
    - CTA sugerido
    - Produto indicado
    """

    def __init__(self, ai_service: AIService):
        self.ai_service = ai_service

    async def strategize(
        self,
        analyzed_keywords: List[Dict],
        product: str
    ) -> List[Dict]:
        """
        Criar estratégia para cada keyword
        """
        logger.info(f"SEO Agent criando estratégia para {len(analyzed_keywords)} keywords")

        strategies = []
        for item in analyzed_keywords:
            keyword = item["keyword"]
            intent = item["intent"]

            # Generate strategy using Claude
            strategy = await self.ai_service.generate_seo_strategy(
                keyword,
                intent,
                product
            )

            # Add scoring
            traffic_score = ScoringService.calculate_traffic_score(
                intent=intent,
                pain_score=item["pain_score"],
                money_score=item["money_score"],
                search_volume=0,  # Would fetch from API
                competition="medium"  # Would fetch from API
            )

            strategies.append({
                **item,
                "recommended_title": strategy.get("title"),
                "recommended_type": strategy.get("content_type"),
                "recommended_cta": strategy.get("cta"),
                "cluster": strategy.get("cluster_keywords", []),
                "monetization": strategy.get("monetization"),
                "traffic_score": traffic_score,
                "priority": ScoringService.get_priority(traffic_score)
            })

        logger.info(f"SEO Agent completou {len(strategies)} estratégias")
        return strategies
