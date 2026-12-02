from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import agent, jobs, matching, recommendations, resumes

app = FastAPI(
    title="Job Pilot",
    description=(
        "Plataforma de análise de oportunidades profissionais com IA. "
        "Analisa descrições de vagas e currículos, identifica compatibilidades e lacunas "
        "e recomenda ações de preparação."
    ),
    version="0.6.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(jobs.router, prefix="/api/v1", tags=["Vagas"])
app.include_router(resumes.router, prefix="/api/v1/resumes", tags=["Currículos"])
app.include_router(matching.router, prefix="/api/v1", tags=["Compatibilidade"])
app.include_router(recommendations.router, prefix="/api/v1", tags=["Recomendações (RAG)"])
app.include_router(agent.router, prefix="/api/v1/agent", tags=["Agente Planejador"])
