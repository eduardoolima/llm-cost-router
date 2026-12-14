# LLM Gateway & Cost Router

🇺🇸 **English** | 🇧🇷 [Leia em Português](#-versão-em-português)

A lightweight API Gateway built with **Python and FastAPI** for centralized request routing across multiple Large Language Model (LLM) providers, including **Google Gemini, Groq, and OpenAI**.

The project provides centralized model access, real-time budget enforcement, per-request token limits, and persistent cost auditing using **SQLite**.

---

## 🇺🇸 English Version

### Architecture & Technical Decisions

- **Adapter Pattern (`providers.py`):** Provides a unified abstraction over different provider SDKs (`google-genai` and OpenAI-compatible clients), standardizing request handling and token usage metrics (`input_tokens` and `output_tokens`).
- **Financial Circuit Breaker (`main.py`):** Implements preventive request blocking (`HTTP 429`) when cumulative spending reaches the configured `MAX_BUDGET_USD` limit. Also enforces a per-request `max_tokens` limit to prevent excessive usage and unexpected costs.
- **Granular Pricing Engine (`pricing.py`):** Calculates request costs based on configurable input and output token rates per model, expressed per million tokens.
- **Transactional Auditing (`database.py`):** Uses SQLite to persist usage records, enabling historical traceability, cost analysis by provider and model, and real-time budget monitoring.

### Project Structure

```text
llm-cost-router/
├── .env.example        # Environment variables template
├── .gitignore          # Git ignore rules
├── requirements.txt    # Python dependencies
├── database.py         # SQLite initialization and usage logging
├── pricing.py          # Model pricing and cost calculation
├── providers.py        # LLM provider adapters
└── main.py             # FastAPI application, schemas, and API routes
```

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/v1/chat` | Routes a prompt to the selected provider/model, enforces budget limits, calculates costs, and logs usage. |
| GET | `/v1/usage` | Returns budget information, total spending, remaining balance, and budget utilization. |

### Example Request

**POST `/v1/chat`**

```json
{
  "provider": "gemini",
  "model": "gemini-3.5-flash-lite",
  "prompt": "Explain what an LLM router is in one sentence.",
  "max_tokens": 150
}
```

### Example Response

**HTTP 200 OK**

```json
{
  "provider": "gemini",
  "model": "gemini-3.5-flash-lite",
  "response": "An LLM router is a middleware layer that directs incoming prompts to the optimal language model based on cost, latency, and capability constraints.",
  "usage": {
    "input_tokens": 14,
    "output_tokens": 28,
    "total_tokens": 42,
    "cost_usd": 0.000009
  },
  "remaining_budget_usd": 4.999991
}
```

### Running Locally

**1. Clone the repository**

```bash
git clone https://github.com/eduardoolima/llm-cost-router.git
cd llm-cost-router
```

**2. Create a virtual environment**

```bash
python -m venv venv
```

**3. Activate the virtual environment**

Windows (PowerShell):

```powershell
.\venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source venv/bin/activate
```

**4. Install dependencies**

```bash
pip install -r requirements.txt
```

**5. Configure environment variables**

Copy `.env.example` to `.env` and configure your API keys:

```env
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
OPENAI_API_KEY=your_optional_openai_api_key

MAX_BUDGET_USD=5.00
```

**6. Start the development server**

```bash
uvicorn main:app --reload
```

**7. Explore the API documentation**

Open the following URL in your browser:

[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

FastAPI's interactive Swagger UI allows you to explore and test the available endpoints.

---

## 🇧🇷 Versão em Português

Um API Gateway leve, desenvolvido com **Python e FastAPI**, para centralizar o roteamento de requisições entre diferentes provedores de Large Language Models (LLMs), incluindo **Google Gemini, Groq e OpenAI**.

O projeto oferece acesso centralizado aos modelos, controle de orçamento em tempo real, limites de tokens por requisição e auditoria persistente de custos utilizando **SQLite**.

### Arquitetura e Decisões Técnicas

- **Padrão Adapter (`providers.py`):** Implementa uma camada de abstração unificada sobre os diferentes SDKs dos provedores (`google-genai` e clientes compatíveis com OpenAI), padronizando o processamento das requisições e as métricas de consumo (`input_tokens` e `output_tokens`).
- **Circuit Breaker Financeiro (`main.py`):** Implementa o bloqueio preventivo de requisições (`HTTP 429`) quando o gasto acumulado atinge o limite configurado em `MAX_BUDGET_USD`. Também aplica um limite de `max_tokens` por requisição para evitar consumo excessivo e custos inesperados.
- **Motor de Precificação Granular (`pricing.py`):** Calcula o custo das requisições com base em tarifas configuráveis de tokens de entrada e saída para cada modelo, considerando os valores por milhão de tokens.
- **Auditoria Transacional (`database.py`):** Utiliza SQLite para persistir os registros de utilização, permitindo rastreabilidade histórica, análise de custos por provedor e modelo e monitoramento do orçamento em tempo real.

### Estrutura do Projeto

```text
llm-cost-router/
├── .env.example        # Modelo de variáveis de ambiente
├── .gitignore          # Arquivos ignorados pelo Git
├── requirements.txt    # Dependências Python
├── database.py         # Inicialização do SQLite e registro de uso
├── pricing.py          # Precificação dos modelos e cálculo de custos
├── providers.py        # Adaptadores dos provedores de LLM
└── main.py             # Aplicação FastAPI, schemas e rotas da API
```

### Endpoints da API

| Método | Endpoint | Descrição |
|---|---|---|
| POST | `/v1/chat` | Encaminha um prompt ao provedor/modelo selecionado, valida o orçamento, calcula os custos e registra a utilização. |
| GET | `/v1/usage` | Retorna informações do orçamento, gastos acumulados, saldo disponível e percentual de utilização. |

### Exemplo de Requisição

**POST `/v1/chat`**

```json
{
  "provider": "gemini",
  "model": "gemini-3.5-flash-lite",
  "prompt": "Explique em uma frase o que é um roteador de LLMs.",
  "max_tokens": 150
}
```

### Exemplo de Resposta

**HTTP 200 OK**

```json
{
  "provider": "gemini",
  "model": "gemini-3.5-flash-lite",
  "response": "Um roteador de LLMs é uma camada intermediária que direciona prompts para o modelo de linguagem mais adequado, considerando custo, latência e capacidade.",
  "usage": {
    "input_tokens": 14,
    "output_tokens": 28,
    "total_tokens": 42,
    "cost_usd": 0.000009
  },
  "remaining_budget_usd": 4.999991
}
```

### Executando Localmente

**1. Clone o repositório**

```bash
git clone https://github.com/eduardoolima/llm-cost-router.git
cd llm-cost-router
```

**2. Crie um ambiente virtual**

```bash
python -m venv venv
```

**3. Ative o ambiente virtual**

Windows (PowerShell):

```powershell
.\venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source venv/bin/activate
```

**4. Instale as dependências**

```bash
pip install -r requirements.txt
```

**5. Configure as variáveis de ambiente**

Copie o arquivo `.env.example` para `.env` e configure suas chaves de API:

```env
GEMINI_API_KEY=sua_chave_gemini
GROQ_API_KEY=sua_chave_groq
OPENAI_API_KEY=sua_chave_openai_opcional

MAX_BUDGET_USD=5.00
```

**6. Inicie o servidor de desenvolvimento**

```bash
uvicorn main:app --reload
```

**7. Acesse a documentação interativa**

Abra o endereço abaixo no navegador:

[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

A interface Swagger UI do FastAPI permite explorar e testar interativamente os endpoints disponíveis.

---

## License

This project is available under the license specified in the repository.