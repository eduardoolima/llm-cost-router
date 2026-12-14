import os
from contextlib import asynccontextmanager
from typing import Literal
from dotenv import load_dotenv

load_dotenv(override=True)

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from database import init_db, get_total_spent, log_usage
from pricing import calculate_cost, PRICING_TABLE
from providers import call_openai, call_gemini, call_groq

load_dotenv()

MAX_BUDGET_USD = float(os.getenv("MAX_BUDGET_USD", "5.00"))
MAX_TOKENS_PER_REQUEST = 2048  # Trava de segurança por requisição

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(
    title="LLM Gateway & Cost Router",
    description="Roteador de requisições para OpenAI, Grok e Gemini com controle de tokens e orçamento.",
    version="1.0.0",
    lifespan=lifespan
)

# --- DTOs (Schemas Pydantic) ---

class ChatRequest(BaseModel):
    provider: Literal["openai", "gemini", "groq"]
    model: str = Field(..., examples=["gpt-4o-mini", "gemini-3.5-flash", "qwen/qwen3.8-27b"])
    prompt: str = Field(..., min_length=1, max_length=10000)
    max_tokens: int = Field(default=512, ge=1, le=MAX_TOKENS_PER_REQUEST)

class ChatResponse(BaseModel):
    provider: str
    model: str
    response: str
    usage: dict[str, int | float]
    remaining_budget_usd: float

# --- Endpoints ---

@app.post("/v1/chat", response_model=ChatResponse)
def route_chat(request: ChatRequest):
    # 1. Validação do modelo suportado
    if request.model not in PRICING_TABLE:
        raise HTTPException(
            status_code=400, 
            detail=f"Modelo '{request.model}' não suportado. Opções: {list(PRICING_TABLE.keys())}"
        )

    # 2. Verificação de orçamento (Circuit Breaker financeiro)
    current_spent = get_total_spent()
    if current_spent >= MAX_BUDGET_USD:
        raise HTTPException(
            status_code=429,
            detail=f"Orçamento limite de ${MAX_BUDGET_USD:.2f} atingido. Gasto atual: ${current_spent:.4f}"
        )

    # 3. Roteamento para o provedor
    try:
        if request.provider == "openai":
            text, in_tokens, out_tokens = call_openai(request.prompt, request.model, request.max_tokens)
        elif request.provider == "gemini":
            text, in_tokens, out_tokens = call_gemini(request.prompt, request.model, request.max_tokens)
        elif request.provider == "groq":
            text, in_tokens, out_tokens = call_groq(request.prompt, request.model, request.max_tokens)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Erro na comunicação com {request.provider}: {str(e)}")

    # 4. Cálculo de custo e persistência
    cost = calculate_cost(request.model, in_tokens, out_tokens)
    log_usage(request.provider, request.model, in_tokens, out_tokens, cost)
    
    new_total = current_spent + cost

    return ChatResponse(
        provider=request.provider,
        model=request.model,
        response=text,
        usage={
            "input_tokens": in_tokens,
            "output_tokens": out_tokens,
            "total_tokens": in_tokens + out_tokens,
            "cost_usd": cost
        },
        remaining_budget_usd=round(MAX_BUDGET_USD - new_total, 6)
    )

@app.get("/v1/usage")
def get_usage_summary():
    spent = get_total_spent()
    return {
        "max_budget_usd": MAX_BUDGET_USD,
        "total_spent_usd": round(spent, 6),
        "remaining_budget_usd": round(max(0.0, MAX_BUDGET_USD - spent), 6),
        "budget_utilized_percent": round((spent / MAX_BUDGET_USD) * 100, 2) if MAX_BUDGET_USD > 0 else 0
    }