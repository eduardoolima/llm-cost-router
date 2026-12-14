# Valores em USD por 1.000.000 de tokens
PRICING_TABLE: dict[str, dict[str, float]] = {
    # OpenAI
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4o": {"input": 2.50, "output": 10.00},
    # Google Gemini
    "gemini-3.5-flash-lite": {"input": 0.075, "output": 0.30},
    "gemini-3.5-flash": {"input": 0.15, "output": 0.60},
    # Groq (Open-weight models)
    "openai/gpt-oss-20b": {"input": 0.10, "output": 0.50},
    "openai/gpt-oss-120b": {"input": 0.15, "output": 0.75},
    "qwen/qwen3.8-27b": {"input": 0.15, "output": 0.60},
}

def calculate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """Calcula o custo exato em USD da requisição."""
    if model not in PRICING_TABLE:
        raise ValueError(f"Tabela de preços não configurada para o modelo: {model}")

    rates = PRICING_TABLE[model]
    input_cost = (input_tokens / 1_000_000) * rates["input"]
    output_cost = (output_tokens / 1_000_000) * rates["output"]
    
    return round(input_cost + output_cost, 6)