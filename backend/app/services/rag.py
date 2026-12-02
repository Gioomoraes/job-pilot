import os
import chromadb
from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
from google import genai

from app.core.config import get_settings
from app.models.rag import StudyGuideItem

# Diretório persistente local para o ChromaDB (ignorado pelo Git)
CHROMA_PERSIST_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "chroma_db"
)


class GeminiEmbeddingFunction(EmbeddingFunction[Documents]):
    """
    Função de embedding oficial utilizando a API Google Gemini (modelo gemini-embedding-001).
    Gera vetores densos de 3072 dimensões para busca semântica no ChromaDB.
    """

    def __init__(self) -> None:
        settings = get_settings()
        self.client = genai.Client(
            api_key=settings.gemini_api_key.get_secret_value()
        )

    def __call__(self, input: Documents) -> Embeddings:
        embeddings: list[list[float]] = []
        for text in input:
            res = self.client.models.embed_content(
                model="gemini-embedding-001",
                contents=text,
            )
            embeddings.append(res.embeddings[0].values)
        return embeddings


# Base de conhecimento curada com guias técnicos de referência
_KNOWLEDGE_BASE = [
    {
        "id": "python",
        "topico": "Python",
        "document": (
            "Python linguagem de programação interpretada de alto nível, tipagem dinâmica forte. "
            "Muito utilizada em desenvolvimento backend, automação de processos, scripts e inteligência artificial. "
            "Conceitos essenciais: funções, classes, decorators, generators, asyncio, type hints."
        ),
        "descricao": "Linguagem de alto nível versátil, padrão da indústria em IA, automação e APIs modernas.",
        "plano_de_estudo": [
            "1. Revisar recursos modernos do Python 3.10+ (Pattern Matching, Type Hints, Decorators).",
            "2. Compreender geradores, context managers e programação assíncrona (asyncio).",
            "3. Desenvolver pequenos utilitários e APIs REST orientadas a boas práticas PEP 8.",
        ],
        "documentacao_oficial": "https://docs.python.org/3/",
    },
    {
        "id": "fastapi",
        "topico": "FastAPI",
        "document": (
            "FastAPI framework web moderno e de alta performance para construir APIs REST com Python. "
            "Baseado em Pydantic para validação de dados e Starlette para async. "
            "Suporta injeção de dependências, documentação automática OpenAPI Swagger e ASGI."
        ),
        "descricao": "Framework web de alto desempenho para APIs Python rápidas com validação robusta.",
        "plano_de_estudo": [
            "1. Praticar declaração de rotas, validação de schemas com Pydantic e query/path parameters.",
            "2. Explorar o sistema de injeção de dependências (Depends) para autenticação e banco.",
            "3. Implementar testes automatizados para os endpoints com pytest e TestClient.",
        ],
        "documentacao_oficial": "https://fastapi.tiangolo.com/",
    },
    {
        "id": "postgresql",
        "topico": "PostgreSQL",
        "document": (
            "PostgreSQL banco de dados relacional SQL open source robusto e avançado. "
            "Conformidade ACID, suporte a JSONB, índices B-Tree e GIN, integridade referencial, transações."
        ),
        "descricao": "O banco de dados relacional open-source mais confiável e utilizado pelo mercado corporativo.",
        "plano_de_estudo": [
            "1. Praticar modelagem de banco relacional: tabelas, chaves primárias e estrangeiras, índices.",
            "2. Escrever consultas SQL eficientes com JOINs, agregações e subqueries.",
            "3. Integrar com aplicações Python utilizando bibliotecas assíncronas (asyncpg/SQLAlchemy).",
        ],
        "documentacao_oficial": "https://www.postgresql.org/docs/",
    },
    {
        "id": "docker",
        "topico": "Docker",
        "document": (
            "Docker tecnologia de contêineres para empacotamento e isolamento de aplicações. "
            "Criação de imagens com Dockerfile, gerenciamento multi-contêiner com Docker Compose, volumes e networks."
        ),
        "descricao": "Plataforma de virtualização em contêineres para padronizar ambientes de desenvolvimento e produção.",
        "plano_de_estudo": [
            "1. Escrever Dockerfiles otimizados com multi-stage build para projetos Python.",
            "2. Utilizar Docker Compose para orquestrar a aplicação junto com banco de dados local.",
            "3. Compreender mapeamento de portas, variáveis de ambiente e persistência de volumes.",
        ],
        "documentacao_oficial": "https://docs.docker.com/",
    },
    {
        "id": "kubernetes",
        "topico": "Kubernetes",
        "document": (
            "Kubernetes k8s orquestrador de contêineres em escala para implantação, escalabilidade e resiliência. "
            "Conceitos de Pods, Deployments, Services, ConfigMaps, Secrets, Ingress e Helm."
        ),
        "descricao": "Orquestrador padrão da indústria para gerenciar contêineres e microsserviços em produção.",
        "plano_de_estudo": [
            "1. Instalar o Minikube ou Kind para praticar em cluster local.",
            "2. Criar manifestos YAML de Deployment e Service (ClusterIP e NodePort).",
            "3. Entender como configurar variáveis de ambiente e segredos com ConfigMaps e Secrets.",
        ],
        "documentacao_oficial": "https://kubernetes.io/docs/",
    },
    {
        "id": "aws",
        "topico": "AWS (Amazon Web Services)",
        "document": (
            "AWS nuvem pública cloud computing computação em nuvem serviços de infraestrutura. "
            "Amazon EC2 máquinas virtuais, S3 armazenamento de objetos, RDS banco de dados relacional, Lambda serverless, IAM permissões."
        ),
        "descricao": "A maior provedora de computação em nuvem do mundo, essencial para infraestrutura moderna.",
        "plano_de_estudo": [
            "1. Criar uma conta no nível gratuito e explorar os conceitos fundamentais de IAM e VPC.",
            "2. Praticar armazenamento seguro de arquivos estáticos no Amazon S3.",
            "3. Hospedar uma API ou função serverless no AWS Lambda ou contêiner no ECS.",
        ],
        "documentacao_oficial": "https://aws.amazon.com/pt/getting-started/",
    },
    {
        "id": "go",
        "topico": "Go (Golang)",
        "document": (
            "Go Golang linguagem de programação compilada desenvolvida pela Google. "
            "Foco em simplicidade, tipagem estática, alta concorrência com goroutines e channels, microsserviços e performance extrema."
        ),
        "descricao": "Linguagem compilada de alta performance, referência para microsserviços e ferramentas de infraestrutura.",
        "plano_de_estudo": [
            "1. Praticar o tour oficial da linguagem (A Tour of Go) para entender sintaxe, structs e interfaces.",
            "2. Compreender os primitivos de concorrência: goroutines, channels e select.",
            "3. Construir uma API REST simples utilizando o pacote padrão net/http ou framework Gin.",
        ],
        "documentacao_oficial": "https://go.dev/doc/",
    },
    {
        "id": "git",
        "topico": "Git & GitHub",
        "document": (
            "Git controle de versão distribuído histórico de alterações branches commits pull requests. "
            "GitHub colaboração de código repositórios remotos code review GitHub Actions."
        ),
        "descricao": "O padrão universal para versionamento de código e colaboração entre times de engenharia.",
        "plano_de_estudo": [
            "1. Dominar fluxo diário: branches temáticas, commits convencionais e abertura de Pull Requests.",
            "2. Praticar comandos intermediários como rebase interativo, cherry-pick e resolução de conflitos.",
            "3. Criar pipelines de automação básicos com GitHub Actions.",
        ],
        "documentacao_oficial": "https://git-scm.com/doc",
    },
    {
        "id": "cicd",
        "topico": "CI/CD & GitHub Actions",
        "document": (
            "CI/CD integração contínua e entrega contínua pipelines automatizados testes lint build deploy. "
            "GitHub Actions workflows automação de testes de software e entrega de contêineres."
        ),
        "descricao": "Prática essencial para automatizar testes, verificação de qualidade e deploy de software.",
        "plano_de_estudo": [
            "1. Criar um workflow `.github/workflows/ci.yml` para rodar testes a cada push ou PR.",
            "2. Adicionar etapas de verificação de qualidade de código (linters e formatação).",
            "3. Automatizar o build e publicação de imagens Docker.",
        ],
        "documentacao_oficial": "https://docs.github.com/pt/actions",
    },
    {
        "id": "rag_ai",
        "topico": "RAG & IA Generativa",
        "document": (
            "RAG Retrieval-Augmented Generation IA generativa LLMs embeddings bancos de dados vetoriais ChromaDB. "
            "Busca semântica recuperação de contexto relevante para enriquecer respostas de modelos de linguagem."
        ),
        "descricao": "Arquitetura que une o poder dos LLMs a bancos vetoriais para respostas precisas e contextualizadas.",
        "plano_de_estudo": [
            "1. Compreender o conceito de embeddings (representações vetoriais de texto) e similaridade de cosseno.",
            "2. Utilizar o ChromaDB para indexar e consultar documentos semanticamente.",
            "3. Injetar os trechos recuperados nos prompts dos LLMs para evitar alucinações.",
        ],
        "documentacao_oficial": "https://ai.google.dev/docs",
    },
]


class RAGService:
    """
    Serviço de RAG com ChromaDB persistente e Embeddings nativos do Gemini.
    """

    def __init__(self) -> None:
        self.client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
        self.embedding_function = GeminiEmbeddingFunction()
        self.collection = self.client.get_or_create_collection(
            name="study_guides_gemini",
            embedding_function=self.embedding_function,
            metadata={"description": "Guias técnicos para cobrimento de gaps com Gemini Embeddings"},
        )
        self._ensure_knowledge_base_indexed()

    def _ensure_knowledge_base_indexed(self) -> None:
        """
        Garante que os documentos de referência estejam vetorizados e indexados no ChromaDB.
        """
        existing_ids = set(self.collection.get()["ids"])

        ids_to_add: list[str] = []
        documents_to_add: list[str] = []
        metadatas_to_add: list[dict] = []

        for item in _KNOWLEDGE_BASE:
            if item["id"] not in existing_ids:
                ids_to_add.append(item["id"])
                documents_to_add.append(item["document"])
                metadatas_to_add.append({
                    "topico": item["topico"],
                    "descricao": item["descricao"],
                    "plano_de_estudo": "\n".join(item["plano_de_estudo"]),
                    "documentacao_oficial": item["documentacao_oficial"],
                })

        if ids_to_add:
            self.collection.add(
                ids=ids_to_add,
                documents=documents_to_add,
                metadatas=metadatas_to_add,
            )

    def retrieve_guidelines_for_gaps(self, gaps: list[str]) -> list[StudyGuideItem]:
        """
        Para cada gap técnico, realiza a busca vetorial por similaridade semântica
        e retorna o guia mais relevante.
        """
        results: list[StudyGuideItem] = []
        seen_topics: set[str] = set()

        for gap in gaps:
            gap_clean = gap.strip()
            if not gap_clean:
                continue

            query_res = self.collection.query(
                query_texts=[gap_clean],
                n_results=1,
            )

            if not query_res["ids"] or not query_res["ids"][0]:
                continue

            meta = query_res["metadatas"][0][0]
            distance = query_res["distances"][0][0] if query_res.get("distances") else 0.5
            relevance = round(max(0.0, 1.0 - (distance / 2.0)), 2)

            topico = str(meta["topico"])
            if topico in seen_topics:
                continue
            seen_topics.add(topico)

            plano_list = str(meta["plano_de_estudo"]).split("\n")

            results.append(
                StudyGuideItem(
                    topico=topico,
                    relevancia_score=relevance,
                    descricao=str(meta["descricao"]),
                    plano_de_estudo=plano_list,
                    documentacao_oficial=str(meta["documentacao_oficial"]),
                )
            )

        return results


# Singleton
_rag_service: RAGService | None = None


def get_rag_service() -> RAGService:
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
    return _rag_service
