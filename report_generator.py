import json
import os

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
REPORT_FILENAME = "reporte_feedback_appstore.md"


def generate_report(
    original_text: str,
    translated_text: str,
    tokens_es: int,
    tokens_en: int,
    token_summary: dict,
    cost_summary: dict,
    json_es: dict,
    json_en: dict,
):
    os.makedirs(RESULTS_DIR, exist_ok=True)
    report_path = os.path.join(RESULTS_DIR, REPORT_FILENAME)
    diff_tokens = tokens_es - tokens_en
    savings_pct_tokens = (
        round((1 - tokens_en / tokens_es) * 100, 2) if tokens_es > 0 else 0
    )

    lines = []
    lines.append("# Procesamiento de Feedback de Usuarios")
    lines.append("")
    lines.append("## Reseña original")
    lines.append("")
    lines.append(f"{original_text}")
    lines.append("")
    lines.append("## Traducción")
    lines.append("")
    lines.append(f"{translated_text}")
    lines.append("")
    lines.append("## Tokens")
    lines.append("")
    lines.append("| Idioma | Tokens |")
    lines.append("|--------|--------|")
    lines.append(f"| Español | {tokens_es} |")
    lines.append(f"| Inglés | {tokens_en} |")
    lines.append(f"| Diferencia | {diff_tokens} |")
    lines.append("")
    lines.append("## Proyección diaria")
    lines.append("")
    lines.append(f"- **Español:** {token_summary['spanish']['daily']:,} tokens/día")
    lines.append(f"- **Inglés:** {token_summary['english']['daily']:,} tokens/día")
    lines.append(f"- **Diferencia:** {token_summary['difference']['daily']:,} tokens/día")
    lines.append("")
    lines.append("## Proyección mensual")
    lines.append("")
    lines.append(f"- **Español:** {token_summary['spanish']['monthly']:,} tokens/mes")
    lines.append(f"- **Inglés:** {token_summary['english']['monthly']:,} tokens/mes")
    lines.append(f"- **Diferencia:** {token_summary['difference']['monthly']:,} tokens/mes")
    lines.append(f"- **Ahorro porcentual:** {token_summary['savings_percentage']}%")
    lines.append("")
    lines.append("## Costos")
    lines.append("")
    lines.append(f"Costo por millón de tokens: ${cost_summary['cost_per_million']} USD")
    lines.append("")
    lines.append("| Concepto | Costo mensual (USD) |")
    lines.append("|----------|--------------------|")
    lines.append(f"| Español | ${cost_summary['monthly_cost_spanish']} |")
    lines.append(f"| Inglés | ${cost_summary['monthly_cost_english']} |")
    lines.append(f"| Ahorro | ${cost_summary['monthly_savings']} |")
    lines.append(f"| Porcentaje | {cost_summary['savings_percentage']}% |")
    lines.append("")
    lines.append("## JSON diseñado")
    lines.append("")
    lines.append("### Respuesta del LLM (inglés)")
    lines.append("")
    lines.append("```json")
    lines.append(json.dumps(json_en, indent=2, ensure_ascii=False))
    lines.append("```")
    lines.append("")
    lines.append("### Respuesta traducida al español")
    lines.append("")
    lines.append("```json")
    lines.append(json.dumps(json_es, indent=2, ensure_ascii=False))
    lines.append("```")
    lines.append("")
    lines.append("## Conclusión")
    lines.append("")
    lines.append(
        "La traducción previa de reseñas de español a inglés reduce significativamente "
        "el costo de procesamiento del LLM. Esto se debe a que el tokenizador "
        f"`o200k_base` codifica el texto en inglés con menos tokens ({tokens_en}) "
        f"que el texto original en español ({tokens_es}), generando un ahorro del "
        f"{savings_pct_tokens}% por reseña. Al proyectar a 10,000 reseñas diarias "
        f"durante 30 días, el ahorro mensual asciende a aproximadamente "
        f"${cost_summary['monthly_savings']} USD, lo que representa un "
        f"{cost_summary['savings_percentage']}% de reducción en costos operativos."
    )
    lines.append("")

    content = "\n".join(lines)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(content)
    return report_path
