from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.database import get_db
from app.schemas.analysis import (
    AnalysisRequest,
    AnalysisResponse,
    AnalysisStatusResponse
)
from app.database.models import Project, Analysis, Keyword
from app.agents.scout_agent import ScoutAgent
from app.agents.analyst_agent import AnalystAgent
from app.agents.seo_agent import SEOAgent
from app.services.keyword_service import KeywordService
from app.services.ai_service import AIService
from app.core.config import settings

import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize services
keyword_service = KeywordService(settings.tavily_api_key)
ai_service = AIService()
scout = ScoutAgent(keyword_service)
analyst = AnalystAgent(ai_service)
seo_agent = SEOAgent(ai_service)


@router.post("/analyze", response_model=dict)
async def start_analysis(
    request: AnalysisRequest,
    db: Session = Depends(get_db)
):
    """
    POST /api/analyze

    Inicia análise completa do nicho/produto
    """

    logger.info(f"Análise iniciada: {request.niche} - {request.product}")

    # Create project
    project = Project(
        name=f"{request.niche} - {request.product}",
        niche=request.niche,
        product=request.product,
        target_country=request.target_country
    )
    db.add(project)
    db.commit()

    # Create analysis record
    analysis = Analysis(project_id=project.id, status="processing")
    db.add(analysis)
    db.commit()

    try:
        # ETAPA 1: Scout - Find keywords
        keywords = await scout.scout(request.niche, request.product)

        # ETAPA 2: Analyst - Analyze keywords
        analyzed = await analyst.analyze(keywords, request.niche)

        # ETAPA 3: SEO Agent - Create strategy
        strategies = await seo_agent.strategize(analyzed, request.product)

        # Save to database
        for strategy in strategies:
            keyword_obj = Keyword(
                analysis_id=analysis.id,
                keyword=strategy["keyword"],
                source=strategy.get("source", "google"),
                intent=strategy.get("intent"),
                pain_score=strategy.get("pain_score"),
                money_score=strategy.get("money_score"),
                traffic_score=strategy.get("traffic_score"),
                recommended_title=strategy.get("recommended_title"),
                recommended_type=strategy.get("recommended_type"),
                recommended_cta=strategy.get("recommended_cta"),
                competition="medium"  # TODO: fetch from API
            )
            db.add(keyword_obj)

        analysis.total_keywords = len(strategies)
        analysis.status = "completed"
        db.commit()

        logger.info(f"Análise completada: {len(strategies)} keywords")

        return {
            "status": "success",
            "analysis_id": analysis.id,
            "project_id": project.id,
            "keywords_found": len(strategies),
            "message": "Análise iniciada com sucesso. Aguarde conclusão..."
        }

    except Exception as e:
        logger.error(f"Erro na análise: {e}")
        analysis.status = "failed"
        db.commit()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analysis/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(
    analysis_id: str,
    db: Session = Depends(get_db)
):
    """
    GET /api/analysis/{id}

    Retorna resultados da análise
    """

    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Análise não encontrada")

    keywords = db.query(Keyword).filter(
        Keyword.analysis_id == analysis_id
    ).order_by(Keyword.traffic_score.desc()).all()

    return AnalysisResponse(
        id=analysis.id,
        project_id=analysis.project_id,
        status=analysis.status,
        total_keywords=len(keywords),
        keywords=[
            {
                "keyword": k.keyword,
                "source": k.source,
                "intent": k.intent,
                "pain_score": k.pain_score,
                "money_score": k.money_score,
                "traffic_score": k.traffic_score,
                "recommended_title": k.recommended_title,
                "recommended_type": k.recommended_type,
                "recommended_cta": k.recommended_cta,
                "competition": k.competition
            }
            for k in keywords
        ]
    )


@router.get("/keywords/{analysis_id}")
async def list_keywords(
    analysis_id: str,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    GET /api/keywords/{analysis_id}

    Lista keywords encontradas (paginado, ordenado por score)
    """

    keywords = db.query(Keyword).filter(
        Keyword.analysis_id == analysis_id
    ).order_by(Keyword.traffic_score.desc()).offset(skip).limit(limit).all()

    return [
        {
            "keyword": k.keyword,
            "source": k.source,
            "traffic_score": k.traffic_score,
            "intent": k.intent,
            "pain_score": k.pain_score,
            "money_score": k.money_score,
            "recommended_title": k.recommended_title,
            "recommended_type": k.recommended_type,
            "priority": "high" if k.traffic_score >= 80 else "medium" if k.traffic_score >= 60 else "low"
        }
        for k in keywords
    ]
