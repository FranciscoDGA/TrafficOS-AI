import logging

logger = logging.getLogger(__name__)


class ScoringService:
    """Calculate keyword scoring"""

    @staticmethod
    def calculate_traffic_score(
        intent: str,
        pain_score: int,
        money_score: int,
        search_volume: int,
        competition: str
    ) -> int:
        """
        Traffic Score = 0-100

        Formula:
        - 30% Volume potential
        - 25% Intent (commercial/transactional > informational)
        - 20% Pain level
        - 15% Low competition
        - 10% Monetization
        """

        score = 0

        # 30% Search volume (0-100)
        if search_volume:
            volume_score = min(100, (search_volume / 1000) * 100)
        else:
            volume_score = 50  # Neutral if unknown
        score += volume_score * 0.30

        # 25% Intent (commercial > transactional > informational)
        intent_weights = {
            "commercial": 100,
            "transactional": 90,
            "informational": 40
        }
        intent_score = intent_weights.get(intent, 50)
        score += intent_score * 0.25

        # 20% Pain level (how urgent)
        score += pain_score * 0.20

        # 15% Low competition
        competition_weights = {
            "low": 100,
            "medium": 60,
            "high": 20
        }
        competition_score = competition_weights.get(competition, 50)
        score += competition_score * 0.15

        # 10% Monetization (can we make money?)
        score += money_score * 0.10

        return min(100, int(score))

    @staticmethod
    def get_priority(score: int) -> str:
        """Classify priority based on score"""
        if score >= 80:
            return "critical"
        elif score >= 60:
            return "high"
        elif score >= 40:
            return "medium"
        else:
            return "low"
