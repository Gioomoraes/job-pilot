from fastapi import APIRouter

from app.models.rag import RecommendationRequest, RecommendationResponse
from app.services.rag import get_rag_service

router = APIRouter()


@router.post(
    "/recommendations",
    response_model=RecommendationResponse,
    summary="Recuperar guias de estudo via RAG (ChromaDB + Embeddings)",
    description=(
        "Recebe uma lista de lacunas técnicas (gaps identificados no match) e consulta "
        "a base vetorial ChromaDB com busca semântica por embeddings, retornando guias "
        "práticos de estudo e documentações oficiais para cobrir cada gap."
    ),
)
def get_recommendations_for_gaps(body: RecommendationRequest) -> RecommendationResponse:
    """
    Executa a busca vetorial por similaridade semântica para os gaps informados.
    """
    rag = get_rag_service()
    guias = rag.retrieve_guidelines_for_gaps(body.gaps)

    return RecommendationResponse(
        total_gaps_consultados=len(body.gaps),
        recomendacoes=guias,
    )
