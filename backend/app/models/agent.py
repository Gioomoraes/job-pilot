from pydantic import BaseModel, Field

from app.models.job import JobAnalysis
from app.models.matching import MatchResult
from app.models.rag import StudyGuideItem
from app.models.resume import ResumeAnalysis


class StudyActionItem(BaseModel):
    """
    Ação prática sugerida pelo Agente Planejador para cobrir uma lacuna ou destacar um diferencial.
    """
    prioridade: str = Field(..., description="Nível de prioridade (Alta, Média ou Baixa)")
    topico: str = Field(..., description="Competência ou tecnologia alvo da ação")
    acao_recomendada: str = Field(
        ...,
        description="Passo prático concreto recomendado com base nos dados reais e no RAG",
    )
    referencia_rag: str | None = Field(
        default=None,
        description="Link de documentação oficial recuperado do banco vetorial (quando aplicável)",
    )


class PreparationPlan(BaseModel):
    """
    Plano estruturado de preparação gerado pelo Planner Agent.
    """
    diagnostico_geral: str = Field(
        ...,
        description="Resumo objetivo da posição do candidato para a vaga analisada",
    )
    pontos_fortes: list[str] = Field(
        default_factory=list,
        description="Competências atendidas que devem ser destacadas na candidatura",
    )
    plano_de_acao: list[StudyActionItem] = Field(
        default_factory=list,
        description="Lista priorizada de ações práticas de preparação",
    )
    dica_entrevista: str = Field(
        ...,
        description="Orientação objetiva de posicionamento para entrevista ou currículo",
    )


class AgentPipelineResponse(BaseModel):
    """
    Resposta consolidada do pipeline de 5 estágios do Job Pilot.
    """
    etapas_executadas: list[str] = Field(
        default_factory=list,
        description="Registro transparente de cada estágio executado pelo pipeline e pelo agente",
    )
    vaga: JobAnalysis = Field(..., description="Dados estruturados extraídos da vaga")
    curriculo: ResumeAnalysis = Field(..., description="Dados estruturados extraídos do currículo")
    compatibilidade: MatchResult = Field(..., description="Resultado determinístico de match e gaps")
    recomendacoes_rag: list[StudyGuideItem] = Field(
        default_factory=list,
        description="Guias técnicos recuperados do ChromaDB via busca semântica",
    )
    plano_preparacao: PreparationPlan = Field(
        ...,
        description="Plano de preparação final sintetizado pelo Planner Agent",
    )
