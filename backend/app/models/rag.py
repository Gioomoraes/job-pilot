from pydantic import BaseModel, Field


class RecommendationRequest(BaseModel):
    """
    Entrada para o serviço de RAG: lista de lacunas ou tecnologias que o candidato precisa desenvolver.
    """
    gaps: list[str] = Field(
        ...,
        min_length=1,
        description="Lista de tecnologias ou competências que foram identificadas como lacunas",
        examples=[["Go", "Kubernetes"]],
    )


class StudyGuideItem(BaseModel):
    """
    Recomendação técnica recuperada da base vetorial para cobrir um gap específico.
    """
    topico: str = Field(..., description="Nome do tópico ou tecnologia")
    relevancia_score: float = Field(..., description="Similaridade semântica da busca (0.0 a 1.0)")
    descricao: str = Field(..., description="Resumo do conceito e importância da tecnologia")
    plano_de_estudo: list[str] = Field(
        default_factory=list,
        description="Passos práticos sugeridos para aprender ou praticar o tópico",
    )
    documentacao_oficial: str = Field(..., description="Link para documentação oficial de referência")


class RecommendationResponse(BaseModel):
    """
    Resposta do RAG contendo as trilhas e materiais recuperados para todos os gaps solicitados.
    """
    total_gaps_consultados: int = Field(..., description="Quantidade de gaps analisados na busca vetorial")
    recomendacoes: list[StudyGuideItem] = Field(
        default_factory=list,
        description="Lista de guias de estudo recuperados semanticamente",
    )
