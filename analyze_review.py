import sys
import os

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "..", "translator_web"),
)

from translator import translate
from token_analysis import (
    count_tokens,
    calculate_tokens_summary,
    calculate_costs,
    REVIEWS_PER_DAY,
    DAYS_PER_MONTH,
    COST_PER_MILLION_TOKENS,
)
from classifier import classify_review
from report_generator import generate_report

REVIEW_TEXT = (
    "La aplicación se cierra inesperadamente cada vez que "
    "intento subir una foto de perfil desde la galería de mi teléfono."
)


def main():
    print("=" * 60)
    print("PROCESAMIENTO DE FEEDBACK DE USUARIOS")
    print("=" * 60)

    original = REVIEW_TEXT
    print(f"\nTexto original:\n{original}")

    translated = translate(original)
    print(f"\nTexto traducido:\n{translated}")

    tokens_es = count_tokens(original)
    tokens_en = count_tokens(translated)
    diff_tokens = tokens_es - tokens_en
    savings_pct_tokens = (
        round((1 - tokens_en / tokens_es) * 100, 2) if tokens_es > 0 else 0
    )

    print(f"\nTokens español: {tokens_es}")
    print(f"Tokens inglés: {tokens_en}")
    print(f"Diferencia: {diff_tokens}")

    print(f"\n{'=' * 60}")
    print("PROYECCIÓN A ESCALA")
    print(f"{'=' * 60}")
    print(f"Reseñas por día: {REVIEWS_PER_DAY:,}")
    print(f"Días por mes: {DAYS_PER_MONTH}")

    token_summary = calculate_tokens_summary(tokens_es, tokens_en)

    print(f"\nEspañol:")
    print(f"  Tokens/día: {token_summary['spanish']['daily']:,}")
    print(f"  Tokens/mes: {token_summary['spanish']['monthly']:,}")
    print(f"\nInglés:")
    print(f"  Tokens/día: {token_summary['english']['daily']:,}")
    print(f"  Tokens/mes: {token_summary['english']['monthly']:,}")
    print(f"\nDiferencia diaria: {token_summary['difference']['daily']:,}")
    print(f"Diferencia mensual: {token_summary['difference']['monthly']:,}")
    print(f"Ahorro porcentual: {token_summary['savings_percentage']}%")

    print(f"\n{'=' * 60}")
    print("CÁLCULO DE COSTOS")
    print(f"{'=' * 60}")
    print(f"Costo por millón de tokens: ${COST_PER_MILLION_TOKENS} USD")

    cost_summary = calculate_costs(token_summary)

    print(f"\nProcesando en español")
    print(f"  Tokens/mes: {token_summary['spanish']['monthly']:,}")
    print(f"  Costo/mes: ${cost_summary['monthly_cost_spanish']} USD")

    print(f"\nProcesando en inglés")
    print(f"  Tokens/mes: {token_summary['english']['monthly']:,}")
    print(f"  Costo/mes: ${cost_summary['monthly_cost_english']} USD")

    print(f"\nAhorro mensual: ${cost_summary['monthly_savings']} USD")
    print(f"Porcentaje: {cost_summary['savings_percentage']}%")

    classification = classify_review(original)
    summary_en = translated
    summary_es = original

    json_en = {
        "error_type": classification["error_type"],
        "component": classification["component"],
        "severity": classification["severity"],
        "summary": summary_en,
        "language": "en",
    }
    json_es = {
        "error_type": classification["error_type"],
        "component": classification["component"],
        "severity": classification["severity"],
        "summary": summary_es,
        "language": "es",
    }

    print(f"\n{'=' * 60}")
    print("JSON DEL LLM (inglés)")
    print(f"{'=' * 60}")
    import json
    print(json.dumps(json_en, indent=2, ensure_ascii=False))

    print(f"\nJSON DEL LLM (español)")
    print("-" * 60)
    print(json.dumps(json_es, indent=2, ensure_ascii=False))

    report_path = generate_report(
        original_text=original,
        translated_text=translated,
        tokens_es=tokens_es,
        tokens_en=tokens_en,
        token_summary=token_summary,
        cost_summary=cost_summary,
        json_es=json_es,
        json_en=json_en,
    )
    print(f"\nReporte generado: {report_path}")

    print(f"\n{'=' * 60}")
    print("RESUMEN FINAL")
    print(f"{'=' * 60}")
    print(
        f"Traducción previa ahorra {savings_pct_tokens}% de tokens "
        f"y ${cost_summary['monthly_savings']} USD/mes a {REVIEWS_PER_DAY:,} reseñas/día."
    )


if __name__ == "__main__":
    main()
