import { FormEvent, useState } from 'react';
import type { AgentPipelineResponse } from './types';

function App() {
  const [descricaoVaga, setDescricaoVaga] = useState('');
  const [arquivoPdf, setArquivoPdf] = useState<File | null>(null);
  const [carregando, setCarregando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  const [resultado, setResultado] = useState<AgentPipelineResponse | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setErro(null);

    if (descricaoVaga.trim().length < 10) {
      setErro('Cole uma descrição de vaga com pelo menos 10 caracteres.');
      return;
    }

    if (!arquivoPdf) {
      setErro('Selecione o arquivo PDF do seu currículo.');
      return;
    }

    const formData = new FormData();
    formData.append('descricao_vaga', descricaoVaga.trim());
    formData.append('file', arquivoPdf);

    setCarregando(true);
    setResultado(null);

    try {
      const response = await fetch('/api/v1/agent/plan', {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Erro ao analisar a vaga e o currículo.');
      }

      setResultado(data as AgentPipelineResponse);
    } catch (err) {
      setErro(err instanceof Error ? err.message : 'Erro inesperado na requisição.');
    } finally {
      setCarregando(false);
    }
  }

  return (
    <div className="container">
      <header className="header">
        <h1>Job Pilot</h1>
        <p>
          Analise vagas e currículos com IA, calcule compatibilidade determinística e receba um
          plano de preparação guiado por RAG.
        </p>
      </header>

      <form className="card form-card" onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="vaga">Descrição da vaga</label>
          <textarea
            id="vaga"
            rows={6}
            placeholder="Cole aqui o texto completo da vaga (requisitos, diferenciais, responsabilidades...)"
            value={descricaoVaga}
            onChange={(e) => setDescricaoVaga(e.target.value)}
            disabled={carregando}
          />
        </div>

        <div className="field">
          <label htmlFor="curriculo">Currículo em PDF</label>
          <input
            id="curriculo"
            type="file"
            accept=".pdf,application/pdf"
            onChange={(e) => setArquivoPdf(e.target.files?.[0] ?? null)}
            disabled={carregando}
          />
        </div>

        {erro && <div className="alert-error">{erro}</div>}

        <button className="btn-primary" type="submit" disabled={carregando}>
          {carregando ? 'Executando pipeline de 5 estágios...' : 'Analisar Compatibilidade'}
        </button>
      </form>

      {resultado && (
        <main className="results">
          <section className="card">
            <h2>Pipeline Executado</h2>
            <ul className="steps-list">
              {resultado.etapas_executadas.map((etapa, idx) => (
                <li key={idx}>{etapa}</li>
              ))}
            </ul>
          </section>

          <section className="card">
            <div className="score-header">
              <div>
                <h2>Compatibilidade</h2>
                <p className="muted">
                  {resultado.vaga.cargo || 'Vaga analisada'}
                  {resultado.vaga.empresa ? ` — ${resultado.vaga.empresa}` : ''}
                </p>
              </div>
              <div className="score-badge">
                <strong>{resultado.compatibilidade.pontuacao_total}%</strong>
                <span>Aderência {resultado.compatibilidade.nivel_aderencia}</span>
              </div>
            </div>

            <p className="summary">{resultado.compatibilidade.resumo_aderencia}</p>

            <div className="grid-2">
              <div>
                <h3>Competências atendidas</h3>
                <div className="tags">
                  {resultado.compatibilidade.skills_atendidas.length > 0 ? (
                    resultado.compatibilidade.skills_atendidas.map((skill, idx) => (
                      <span key={idx} className="tag tag-success">
                        {skill}
                      </span>
                    ))
                  ) : (
                    <span className="muted">Nenhuma identificada</span>
                  )}
                </div>
              </div>

              <div>
                <h3>Gaps identificados</h3>
                <div className="tags">
                  {resultado.compatibilidade.gaps_obrigatorios.map((gap, idx) => (
                    <span key={`ob-${idx}`} className="tag tag-danger">
                      {gap} (Obrigatório)
                    </span>
                  ))}
                  {resultado.compatibilidade.gaps_diferenciais.map((gap, idx) => (
                    <span key={`dif-${idx}`} className="tag tag-warn">
                      {gap} (Diferencial)
                    </span>
                  ))}
                  {resultado.compatibilidade.gaps_obrigatorios.length === 0 &&
                    resultado.compatibilidade.gaps_diferenciais.length === 0 && (
                      <span className="muted">Nenhum gap encontrado</span>
                    )}
                </div>
              </div>
            </div>
          </section>

          {resultado.recomendacoes_rag.length > 0 && (
            <section className="card">
              <h2>Guias de Estudo (RAG / ChromaDB)</h2>
              <div className="stack">
                {resultado.recomendacoes_rag.map((guia, idx) => (
                  <div key={idx} className="subcard">
                    <div className="subcard-header">
                      <strong>{guia.topico}</strong>
                      <span className="muted">Relevância: {guia.relevancia_score}</span>
                    </div>
                    <p>{guia.descricao}</p>
                    <ul>
                      {guia.plano_de_estudo.map((passo, i) => (
                        <li key={i}>{passo}</li>
                      ))}
                    </ul>
                    <a href={guia.documentacao_oficial} target="_blank" rel="noreferrer">
                      Documentação oficial
                    </a>
                  </div>
                ))}
              </div>
            </section>
          )}

          <section className="card">
            <h2>Plano de Preparação (Planner Agent)</h2>
            <p className="summary">{resultado.plano_preparacao.diagnostico_geral}</p>

            {resultado.plano_preparacao.plano_de_acao.length > 0 && (
              <div className="stack">
                {resultado.plano_preparacao.plano_de_acao.map((item, idx) => (
                  <div key={idx} className="subcard">
                    <div className="subcard-header">
                      <strong>{item.topico}</strong>
                      <span className="tag tag-neutral">Prioridade {item.prioridade}</span>
                    </div>
                    <p>{item.acao_recomendada}</p>
                    {item.referencia_rag && (
                      <a href={item.referencia_rag} target="_blank" rel="noreferrer">
                        Material de referência
                      </a>
                    )}
                  </div>
                ))}
              </div>
            )}

            <div className="tip-box">
              <strong>Dica para entrevista:</strong> {resultado.plano_preparacao.dica_entrevista}
            </div>
          </section>
        </main>
      )}
    </div>
  );
}

export default App;
