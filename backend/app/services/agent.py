import json
from google.genai import types

from app.models.agent import AgentPipelineResponse, PreparationPlan
from app.models.job import JobAnalysis
from app.models.matching import MatchResult
from app.models.rag import StudyGuideItem
from app.models.resume import ResumeAnalysis
from app.services.gemini import (
    analyze_job_description,
    analyze_resume_text,
    generate_content_with_fallback,
    get_gemini_client,
)
from app.services.matching import calculate_match
from app.services.pdf import extract_text_from_pdf
from app.services.rag import get_rag_service

_PLANNER_PROMPT = """\
Você é o Agente Planejador de Carreira do Job Pilot.
Seu objetivo é montar um plano de preparação prático para o candidato com base EXCLUSIVAMENTE \
nos dados estruturados abaixo.

REGRAS OBRIGATÓRIAS:
- A pontuação de compatibilidade já foi calculada pelo sistema e NÃO deve ser alterada.
- Se houver qualquer gap (obrigatório ou diferencial), chame primeiro a ferramenta \
`consultar_base_rag` passando os gaps listados para recuperar os guias de estudo oficiais.
- Baseie as recomendações nos guias retornados pela ferramenta RAG e nos pontos fortes reais.
- Não invente experiências, requisitos ou links que não estejam nos dados ou no retorno do RAG.

DADOS ESTRUTURADOS DA ANÁLISE:
- Vaga: {cargo} | Empresa: {empresa} | Nível: {nivel}
- Pontuação calculada: {pontuacao}% (Aderência: {aderencia})
- Competências atendidas: {skills_atendidas}
- Gaps obrigatórios: {gaps_obrigatorios}
- Gaps diferenciais: {gaps_diferenciais}
"""


def _run_planner_agent(
    vaga: JobAnalysis,
    match_result: MatchResult,
    etapas: list[str],
) -> tuple[PreparationPlan, list[StudyGuideItem]]:
    """
    Executa o Planner Agent com Gemini Function Calling para consultar o RAG
    sob demanda e sintetizar o plano de preparação estruturado.
    """
    client = get_gemini_client()
    rag_guides_collected: list[StudyGuideItem] = []

    def consultar_base_rag(gaps: list[str]) -> dict:
        """
        Consulta a base vetorial ChromaDB (RAG) para recuperar guias práticos de estudo
        e links de documentação oficial para a lista de tecnologias/gaps informada.
        """
        guides = get_rag_service().retrieve_guidelines_for_gaps(gaps)
        existing_topics = {g.topico for g in rag_guides_collected}
        for guide in guides:
            if guide.topico not in existing_topics:
                rag_guides_collected.append(guide)
                existing_topics.add(guide.topico)
        return {"guias_recuperados": [g.model_dump() for g in guides]}

    prompt = _PLANNER_PROMPT.format(
        cargo=vaga.cargo or "Não informado",
        empresa=vaga.empresa or "Não informada",
        nivel=vaga.nivel or "Não informado",
        pontuacao=match_result.pontuacao_total,
        aderencia=match_result.nivel_aderencia,
        skills_atendidas=json.dumps(match_result.skills_atendidas, ensure_ascii=False),
        gaps_obrigatorios=json.dumps(match_result.gaps_obrigatorios, ensure_ascii=False),
        gaps_diferenciais=json.dumps(match_result.gaps_diferenciais, ensure_ascii=False),
    )

    contents: list[types.Content] = [
        types.Content(role="user", parts=[types.Part.from_text(text=prompt)])
    ]

    tool_config = types.GenerateContentConfig(
        tools=[consultar_base_rag],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )

    rag_called = False
    for _ in range(3):
        response = generate_content_with_fallback(
            client=client,
            contents=contents,
            config=tool_config,
        )

        if not response.function_calls:
            break

        contents.append(response.candidates[0].content)
        tool_response_parts: list[types.Part] = []

        for fc in response.function_calls:
            if fc.name != "consultar_base_rag":
                continue
            gaps_arg = list(fc.args.get("gaps", [])) if fc.args else []
            result_data = consultar_base_rag(gaps=gaps_arg)
            rag_called = True
            etapas.append(
                f"4. Agente acionou ferramenta RAG: consultar_base_rag(gaps={gaps_arg})."
            )
            tool_response_parts.append(
                types.Part.from_function_response(name=fc.name, response=result_data)
            )

        if not tool_response_parts:
            break

        contents.append(types.Content(role="user", parts=tool_response_parts))

    if not rag_called:
        etapas.append("4. Nenhuma lacuna técnica pendente para consulta no RAG.")

    # Etapa final: gera o plano consolidado respeitando o schema Pydantic
    final_contents = list(contents)
    final_contents.append(
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(
                    text="Agora gere o plano de preparação final estruturado em JSON."
                )
            ],
        )
    )

    structured_response = generate_content_with_fallback(
        client=client,
        contents=final_contents,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=PreparationPlan,
        ),
    )
    etapas.append("5. Plano de preparação estruturado gerado pelo Planner Agent.")

    plan = PreparationPlan.model_validate_json(structured_response.text)
    return plan, rag_guides_collected


def run_planner_agent_pipeline(
    descricao_vaga: str,
    pdf_bytes: bytes,
) -> AgentPipelineResponse:
    """
    Executa o pipeline completo de 5 estágios do Job Pilot:
    1. Extração de texto do currículo em PDF.
    2. Estruturação semântica da vaga e do currículo com Gemini.
    3. Cálculo determinístico de compatibilidade e gaps.
    4. Consulta sob demanda ao RAG pelo Planner Agent (Tool Calling).
    5. Geração do plano de preparação estruturado.
    """
    etapas: list[str] = []

    texto_curriculo, total_paginas = extract_text_from_pdf(pdf_bytes)
    etapas.append(f"1. Currículo PDF processado ({total_paginas} página(s) extraída(s)).")

    vaga: JobAnalysis = analyze_job_description(descricao_vaga)
    curriculo: ResumeAnalysis = analyze_resume_text(texto_curriculo)
    etapas.append(
        f"2. Vaga ({vaga.cargo or 'Cargo não informado'}) e currículo estruturados via Gemini."
    )

    match_result: MatchResult = calculate_match(vaga=vaga, curriculo=curriculo)
    etapas.append(
        f"3. Compatibilidade calculada deterministicamente: "
        f"{match_result.pontuacao_total}% ({match_result.nivel_aderencia})."
    )

    plano, recomendacoes_rag = _run_planner_agent(
        vaga=vaga,
        match_result=match_result,
        etapas=etapas,
    )

    return AgentPipelineResponse(
        etapas_executadas=etapas,
        vaga=vaga,
        curriculo=curriculo,
        compatibilidade=match_result,
        recomendacoes_rag=recomendacoes_rag,
        plano_preparacao=plano,
    )
