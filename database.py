import sqlite3
from datetime import datetime, timezone

DB_NAME = "router_usage.db"

def init_db() -> None:
    """Cria a tabela de registro de consumo caso ainda não exista."""
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS usage_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                provider TEXT NOT NULL,
                model TEXT NOT NULL,
                input_tokens INTEGER NOT NULL,
                output_tokens INTEGER NOT NULL,
                cost_usd REAL NOT NULL
            )
        """)
        conn.commit()

def get_total_spent() -> float:
    """Retorna o valor total já gasto em USD."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.execute("SELECT COALESCE(SUM(cost_usd), 0.0) FROM usage_logs")
        return float(cursor.fetchone()[0])

def log_usage(provider: str, model: str, input_tokens: int, output_tokens: int, cost_usd: float) -> None:
    """Registra uma nova chamada bem-sucedida no banco."""
    now = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            """
            INSERT INTO usage_logs (timestamp, provider, model, input_tokens, output_tokens, cost_usd)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (now, provider, model, input_tokens, output_tokens, cost_usd),
        )
        conn.commit()