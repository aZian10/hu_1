import tiktoken

ENCODING = "o200k_base"
COST_PER_MILLION_TOKENS = 2.50
REVIEWS_PER_DAY = 10_000
DAYS_PER_MONTH = 30


def count_tokens(text: str) -> int:
    if not text or not text.strip():
        return 0
    enc = tiktoken.get_encoding(ENCODING)
    return len(enc.encode(text))


def project_tokens(tokens_per_review: int) -> dict:
    daily = tokens_per_review * REVIEWS_PER_DAY
    monthly = daily * DAYS_PER_MONTH
    return {"daily": daily, "monthly": monthly}


def calculate_tokens_summary(tokens_es: int, tokens_en: int) -> dict:
    proj_es = project_tokens(tokens_es)
    proj_en = project_tokens(tokens_en)
    diff_daily = proj_es["daily"] - proj_en["daily"]
    diff_monthly = proj_es["monthly"] - proj_en["monthly"]
    if proj_es["monthly"] > 0:
        savings_pct = round((1 - proj_en["monthly"] / proj_es["monthly"]) * 100, 2)
    else:
        savings_pct = 0.0
    return {
        "spanish": proj_es,
        "english": proj_en,
        "difference": {"daily": diff_daily, "monthly": diff_monthly},
        "savings_percentage": savings_pct,
    }


def calculate_costs(projection: dict) -> dict:
    cost_es = projection["spanish"]["monthly"] / 1_000_000 * COST_PER_MILLION_TOKENS
    cost_en = projection["english"]["monthly"] / 1_000_000 * COST_PER_MILLION_TOKENS
    savings = cost_es - cost_en
    pct = (1 - cost_en / cost_es) * 100 if cost_es > 0 else 0
    return {
        "cost_per_million": COST_PER_MILLION_TOKENS,
        "monthly_cost_spanish": round(cost_es, 2),
        "monthly_cost_english": round(cost_en, 2),
        "monthly_savings": round(savings, 2),
        "savings_percentage": round(pct, 2),
    }
