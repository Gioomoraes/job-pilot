# Job Pilot ✈️

O **Job Pilot** é uma plataforma inteligente para análise de oportunidades profissionais e currículos utilizando **Inteligência Artificial Generativa (Google Gemini)** e **FastAPI**.

O objetivo do projeto é ajudar profissionais a compreenderem os requisitos reais de vagas de emprego, mapearem suas competências e identificarem com precisão as lacunas técnicas (gaps) para se prepararem melhor para processos seletivos.

---

## 🎯 Funcionalidades Principais

- **Análise Estruturada de Vagas:** Recebe a descrição bruta de qualquer vaga de emprego e extrai de forma padronizada: cargo, nível de senioridade, modalidade, requisitos obrigatórios, diferenciais, tecnologias exigidas e pontos de atenção.
- **Processamento de Currículos em PDF:** Realiza o upload e extração de texto de arquivos PDF de currículos preservando as seções originais.
- **Estruturação Semântica do Currículo com IA:** Mapeia e organiza em JSON todas as competências técnicas, histórico de experiências, formação acadêmica, certificações, idiomas e links do candidato.
- **Motor de Compatibilidade (Match & Gaps):** Cruzamento determinístico entre as exigências da vaga e o perfil do candidato, calculando o percentual de aderência e apontando exatamente quais requisitos faltam para a vaga.
- **Recomendações de Estudo (RAG):** Busca semântica em banco vetorial (`ChromaDB`) com embeddings do Gemini para recuperar guias de estudo e documentações oficiais referentes aos gaps identificados.
- **Agente Planejador (Pipeline Completo):** Endpoint unificado (`/api/v1/agent/plan`) onde o agente em **Gemini (Function Calling)** consulta o RAG sob demanda e gera um plano de preparação personalizado a partir da vaga e do currículo em PDF.

---

## 📐 Princípios do Projeto

1. **O LLM extrai e explica; o código decide:** A inteligência artificial é utilizada estritamente para leitura e compreensão semântica de textos não estruturados. Pontuações, métricas e decisões de compatibilidade são calculadas deterministicamente por regras em Python, evitando alucinações.
2. **Fidelidade estrita aos dados:** O sistema nunca inventa, deduz ou completa informações ausentes nem na vaga, nem no currículo.
3. **Arquitetura Limpa:** Separação clara entre camadas de configuração (`core`), modelos de dados (`models`), serviços de negócio/IA (`services`) e endpoints HTTP (`api`).

---

## 🛠️ Tecnologias Utilizadas

- **Linguagem:** Python 3.13
- **Framework Web:** [FastAPI](https://fastapi.tiangolo.com/) com documentação interativa automática (Swagger UI)
- **Servidor ASGI:** [Uvicorn](https://www.uvicorn.org/)
- **Modelos de Linguagem (LLM):** [Google Gemini API](https://ai.google.dev/) via SDK oficial `google-genai` (modelo `gemini-3.5-flash`)
- **Validação de Dados:** [Pydantic](https://docs.pydantic.dev/) e `pydantic-settings`
- **Manipulação de Documentos:** `pypdf` e `python-multipart`
- **Banco Vetorial & RAG:** `chromadb` integrado com embeddings do Google Gemini (`gemini-embedding-001`)
- **Frontend:** [React](https://react.dev/), [TypeScript](https://www.typescriptlang.org/) e [Vite](https://vite.dev/)

---

## 🚀 Como Executar Localmente

### Pré-requisitos
- Python 3.13+ instalado
- Node.js 18+ e npm (para o frontend)
- Git
- Chave de API do Google Gemini ([obter gratuitamente no Google AI Studio](https://aistudio.google.com/))

### Passo a Passo

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/Gioomoraes/job-pilot.git
   cd job-pilot/backend
   ```

2. **Crie e ative o ambiente virtual:**
   ```powershell
   # Windows (PowerShell)
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure as variáveis de ambiente:**
   ```powershell
   Copy-Item .env.example .env
   ```
   Abra o arquivo `.env` e adicione sua chave:
   ```env
   GEMINI_API_KEY=sua_chave_do_gemini_aqui
   ```

5. **Inicie o servidor backend:**
   ```bash
   uvicorn app.main:app --reload
   ```
   A documentação interativa da API (Swagger UI) ficará disponível em [http://localhost:8000/docs](http://localhost:8000/docs).

6. **Em outro terminal, inicie o frontend (React + Vite):**
   ```bash
   cd ../frontend
   npm install
   npm run dev
   ```
   Acesse a interface visual no navegador em: [http://localhost:5173](http://localhost:5173)

---

## 📁 Estrutura do Projeto

```text
job-pilot/
├── backend/
│   ├── app/
│   │   ├── api/routes/      # Endpoints da API (vagas, currículos, match, recomendações, agente)
│   │   ├── core/            # Configurações e variáveis de ambiente
│   │   ├── models/          # Esquemas de validação Pydantic
│   │   ├── services/        # Serviços (Gemini, PDF, matching, RAG, agente)
│   │   └── main.py          # Ponto de entrada do FastAPI
│   ├── .env.example
│   └── requirements.txt
├── frontend/                # Interface web em React + TypeScript + Vite
├── docs/                    # Documentação detalhada e contratos
│   ├── contrato-da-api.md
│   └── escopo.md
└── README.md
```

---

## 📄 Documentação Adicional

- [Escopo do Produto e Roadmap](docs/escopo.md)
- [Contrato da API de Vagas](docs/contrato-da-api.md)
