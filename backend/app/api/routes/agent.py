from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status

from app.core.config import get_settings
from app.models.agent import AgentPipelineResponse
from app.services.agent import run_planner_agent_pipeline

router = APIRouter()

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024


@router.post(
    "/plan",
    response_model=AgentPipelineResponse,
    summary="Executar pipeline completo de 5 estágios (Agente Planejador)",
    description=(
        "Recebe a descrição de uma vaga e o currículo em PDF e executa o fluxo completo: "
        "(1) leitura do PDF, (2) estruturação da vaga e do currículo com Gemini, "
        "(3) cálculo determinístico de compatibilidade e gaps, (4) consulta sob demanda "
        "ao banco vetorial RAG pelo Planner Agent e (5) geração do plano de preparação."
    ),
)
async def create_preparation_plan(
    descricao_vaga: str = Form(
        ...,
        min_length=10,
        description="Texto integral da descrição da vaga de emprego",
    ),
    file: UploadFile = File(..., description="Arquivo PDF do currículo"),
) -> AgentPipelineResponse:
    """
    Orquestra os 5 estágios do Job Pilot em uma única requisição.
    """
    if not get_settings().gemini_api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="GEMINI_API_KEY não configurada. Adicione a chave no arquivo backend/.env.",
        )

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Apenas arquivos no formato .pdf são aceitos.",
        )

    pdf_bytes = await file.read()
    if len(pdf_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="O arquivo excede o tamanho máximo permitido de 10 MB.",
        )

    try:
        return run_planner_agent_pipeline(
            descricao_vaga=descricao_vaga,
            pdf_bytes=pdf_bytes,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Erro ao executar o pipeline do agente com o Gemini: {exc}",
        )
