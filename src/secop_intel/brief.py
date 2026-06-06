from __future__ import annotations

from pathlib import Path

from .analytics import Summary
from .config import settings

_DEFAULT_PROMPT = Path(__file__).parent / "prompts" / "brief_es.txt"


def load_prompt() -> str:
    """Read the brief prompt from disk so it is editable without touching code."""
    path = Path(settings.brief_prompt_path) if settings.brief_prompt_path else _DEFAULT_PROMPT
    return path.read_text(encoding="utf-8").strip()


def stats_block(summary: Summary, scope: str) -> str:
    """Deterministic facts the narrator may use, and nothing else."""
    lines = [
        f"Alcance: {scope}",
        f"Contratos: {summary.count}",
        f"Valor total: {summary.total_valor:,.0f} COP",
        f"Valor promedio: {summary.avg_valor:,.0f} COP",
        f"Valor mediano: {summary.median_valor:,.0f} COP",
        f"Pyme: {summary.pyme_count} ({summary.pyme_share:.0%})",
    ]
    if summary.top_providers:
        top = summary.top_providers[0]
        lines.append(f"Mayor proveedor: {top.proveedor} ({top.count} contratos, {top.total_valor:,.0f} COP)")
    if summary.by_modalidad:
        m = summary.by_modalidad[0]
        lines.append(f"Modalidad dominante: {m.label} ({m.count})")
    if summary.outliers:
        lines.append(f"Contratos atípicos (valor alto): {len(summary.outliers)}")
    return "\n".join(lines)


def narrate(summary: Summary, scope: str) -> str:
    facts = stats_block(summary, scope)
    if not settings.openai_api_key:
        return _fallback(summary, facts)
    return _llm(facts)


def _llm(facts: str) -> str:
    from openai import OpenAI

    client = OpenAI(api_key=settings.openai_api_key)
    resp = client.chat.completions.create(
        model=settings.judge_model,
        temperature=0.2,
        messages=[
            {"role": "system", "content": load_prompt()},
            {"role": "user", "content": facts},
        ],
    )
    return resp.choices[0].message.content or facts


def _fallback(summary: Summary, facts: str) -> str:
    head = "Brief (plantilla, sin LLM — exporta OPENAI_API_KEY para narrativa):"
    return f"{head}\n{facts}"
