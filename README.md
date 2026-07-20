# TrafficOS AI - Core Engine (Fase 1)

Motor de análise de oportunidades de tráfego orgânico.

## Objetivo

Receber um nicho e produto, pesquisar em múltiplas fontes, analisar intenção de busca, avaliar potencial de dor/monetização, e gerar recomendações estratégicas de conteúdo.

## Arquitetura

### 4-Stage Agent Pipeline

1. **Scout Agent** (Etapa 1): Encontra keywords em Google, YouTube, Reddit
2. **Analyst Agent** (Etapa 2): Analisa intenção de busca, pain level, monetização
3. **SEO Agent** (Etapa 3): Gera estratégia de conteúdo e scoring
4. **Scoring Engine**: Classifica oportunidades por potencial de tráfego

### Stack Técnico

- **Backend**: FastAPI + SQLAlchemy 2.0 + Pydantic v2
- **Database**: PostgreSQL 16 (com RLS para multi-tenant no futuro)
- **LLM**: Claude (Anthropic) com fallback Gemini
- **Search**: Tavily API
- **Cache**: Redis (para Celery no futuro)
- **Deployment**: Docker + Docker Compose

## Setup Local

### 1. Clonar e configurar

```bash
git clone https://github.com/franciscodga/trafficos-ai.git
cd trafficos-ai
cp backend/.env.example backend/.env
```

### 2. Configurar .env

Editar `backend/.env` com suas API keys reais:

```env
CLAUDE_API_KEY=sk-ant-...
GEMINI_API_KEY=AIza...
TAVILY_API_KEY=tvly-...
```

### 3. Rodar com Docker

```bash
docker-compose up
```

Este comando:
- Inicia PostgreSQL 16 em localhost:5432
- Inicia FastAPI em localhost:8000
- Cria tabelas automaticamente

### 4. Testar

#### Health check

```bash
curl http://localhost:8000/health
```

#### Swagger Docs

Acesse: http://localhost:8000/docs

#### POST /api/analyze

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "niche": "emagrecimento",
    "product": "suplemento natural",
    "target_country": "Brasil"
  }'
```

Response:

```json
{
  "status": "success",
  "analysis_id": "uuid",
  "project_id": "uuid",
  "keywords_found": 15,
  "message": "Análise iniciada com sucesso..."
}
```

#### GET /api/analysis/{analysis_id}

```bash
curl http://localhost:8000/api/analysis/{analysis_id}
```

Returns full analysis with ranked keywords.

## Estructura de Projeto

```
trafficos-ai/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI app
│   │   ├── api/routes/analysis.py    # Endpoints
│   │   ├── core/config.py             # Settings
│   │   ├── database/
│   │   │   ├── database.py
│   │   │   └── models.py              # ORM
│   │   ├── schemas/analysis.py        # Pydantic models
│   │   ├── services/
│   │   │   ├── keyword_service.py     # Keyword extraction
│   │   │   ├── ai_service.py          # LLM integration
│   │   │   └── scoring_service.py     # Scoring algorithm
│   │   └── agents/
│   │       ├── scout_agent.py         # Etapa 1
│   │       ├── analyst_agent.py       # Etapa 2
│   │       └── seo_agent.py           # Etapa 3
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .env.example
│   └── .env                           # Local config
├── docker-compose.yml
├── tests/test_analysis.py
└── README.md
```

## API Endpoints

### POST /api/analyze

Inicia análise completa.

**Request:**
```json
{
  "niche": "string (3-255 chars)",
  "product": "string (3-255 chars)",
  "target_country": "string (default: Brasil)"
}
```

**Response:**
```json
{
  "status": "success|failed",
  "analysis_id": "uuid",
  "project_id": "uuid",
  "keywords_found": 0,
  "message": "string"
}
```

### GET /api/analysis/{analysis_id}

Retorna resultado completo com keywords ordenadas por traffic_score.

**Response:**
```json
{
  "id": "uuid",
  "project_id": "uuid",
  "status": "processing|completed|failed",
  "total_keywords": 0,
  "keywords": [
    {
      "keyword": "string",
      "source": "google|youtube|reddit",
      "intent": "informational|commercial|transactional",
      "pain_score": 0-100,
      "money_score": 0-100,
      "traffic_score": 0-100,
      "recommended_title": "string",
      "recommended_type": "pillar|cluster|cornerstone",
      "recommended_cta": "string",
      "search_volume": 0,
      "competition": "low|medium|high"
    }
  ]
}
```

### GET /api/keywords/{analysis_id}

Lista paginada de keywords.

**Query params:**
- skip: int (default: 0)
- limit: int (default: 20)

## Scoring Formula

Traffic Score = 0-100

```
(volume * 0.30) +
(intent_weight * 0.25) +
(pain_score * 0.20) +
(competition_weight * 0.15) +
(money_score * 0.10)
```

### Intent Weights
- commercial: 100
- transactional: 90
- informational: 40

### Competition Weights
- low: 100
- medium: 60
- high: 20

### Priority Classification
- critical: score >= 80
- high: score >= 60
- medium: score >= 40
- low: score < 40

## Próximas Features (Phase 2+)

- ✅ Phase 1: Core Engine (keywords + analysis)
- [ ] Phase 2: Dashboard (UI para visualizar análises)
- [ ] Phase 3: Billing (Stripe integration)
- [ ] Phase 4: Multi-tenant (RLS + tenancy)
- [ ] Phase 5: Async jobs (Celery + Redis)
- [ ] Phase 6: Real-time updates (WebSocket)

## Development

### Rodando testes

```bash
docker-compose up -d db
cd backend
pytest
```

### Logs

```bash
docker-compose logs -f api
```

### Database migrations (Alembic)

```bash
cd backend
alembic init migrations
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```

## Notes

- Nenhum dashboard, billing ou autenticação em Phase 1
- Foco exclusivo no "cérebro" da aplicação
- LLM fallback heurístico se Claude falhar
- Async/await em todo o pipeline
- Validação Pydantic em todas as requests

---

**Status**: 🚀 Em desenvolvimento (Core Engine funcional)
