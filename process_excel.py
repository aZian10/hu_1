import sys
import os

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "..", "translator_web"),
)

import pandas as pd
from translator import translate
from token_analysis import count_tokens, COST_PER_MILLION_TOKENS


def process_excel(filepath: str, column: str = "reseña") -> dict:
    df = pd.read_excel(filepath, engine="openpyxl")
    df = df.dropna(subset=[column])
    df = df[df[column].str.strip() != ""]

    reviews = df[column].tolist()
    total = len(reviews)
    tokens_es_total = 0
    tokens_en_total = 0
    results = []

    for i, review in enumerate(reviews):
        translated = translate(str(review))
        t_es = count_tokens(str(review))
        t_en = count_tokens(translated)
        tokens_es_total += t_es
        tokens_en_total += t_en
        results.append(
            {
                "review": str(review)[:80],
                "tokens_es": t_es,
                "tokens_en": t_en,
                "savings_tokens": t_es - t_en,
            }
        )

    savings = tokens_es_total - tokens_en_total
    pct = (
        round((1 - tokens_en_total / tokens_es_total) * 100, 2)
        if tokens_es_total > 0
        else 0
    )
    cost_savings = (tokens_es_total - tokens_en_total) / 1_000_000 * COST_PER_MILLION_TOKENS

    return {
        "total_reviews_processed": total,
        "tokens_spanish_total": tokens_es_total,
        "tokens_english_total": tokens_en_total,
        "total_savings_tokens": savings,
        "savings_percentage": pct,
        "estimated_cost_savings_usd": round(cost_savings, 2),
        "per_review": results[:10],
    }


if __name__ == "__main__":
    import json

    xlsx = os.path.join(os.path.dirname(__file__), "resenas_productos_50k.xlsx")
    if not os.path.exists(xlsx):
        print(f"File not found: {xlsx}")
        sys.exit(1)

    print(f"Processing: {xlsx}")
    result = process_excel(xlsx)
    print(json.dumps(result, indent=2, ensure_ascii=False))
