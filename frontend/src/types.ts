export interface JobAnalysis {
  cargo: string | null;
  empresa: string | null;
  nivel: string | null;
  modalidade: string | null;
  localizacao: string | null;
  responsabilidades: string[];
  requisitos_obrigatorios: string[];
  diferenciais: string[];
  tecnologias: string[];
  beneficios: string[];
  pontos_de_atencao: string[];
}

export interface MatchResult {
  pontuacao_total: number;
  nivel_aderencia: string;
  total_requisitos_analisados: number;
  skills_atendidas: string[];
  gaps_obrigatorios: string[];
  gaps_diferenciais: string[];
  resumo_aderencia: string;
}

export interface StudyGuideItem {
  topico: string;
  relevancia_score: number;
  descricao: string;
  plano_de_estudo: string[];
  documentacao_oficial: string;
}

export interface StudyActionItem {
  prioridade: string;
  topico: string;
  acao_recomendada: string;
  referencia_rag: string | null;
}

export interface PreparationPlan {
  diagnostico_geral: string;
  pontos_fortes: string[];
  plano_de_acao: StudyActionItem[];
  dica_entrevista: string;
}

export interface AgentPipelineResponse {
  etapas_executadas: string[];
  vaga: JobAnalysis;
  compatibilidade: MatchResult;
  recomendacoes_rag: StudyGuideItem[];
  plano_preparacao: PreparationPlan;
}
