from __future__ import annotations

import typer
from rich.console import Console
from rich.table import Table

from .analytics import Summary, summarize
from .brief import narrate
from .client import SecopClient

app = typer.Typer(add_completion=False, help="Inteligencia de contratación pública (SECOP).")
console = Console()


@app.command()
def brief(
    departamento: str = typer.Option(None, help="Filtra por departamento, ej. Córdoba."),
    sector: str = typer.Option(None, help="Filtra por sector, ej. salud, defensa, educación."),
    categoria: str = typer.Option(None, help="Código UNSPSC, ej. V1.80111600."),
    since: str = typer.Option(None, help="Solo contratos firmados desde esta fecha (YYYY-MM-DD)."),
    limit: int = typer.Option(1000, help="Máximo de contratos a traer."),
) -> None:
    """Trae contratos, calcula cifras y narra un brief comercial."""
    scope = _scope(departamento, sector, categoria, since)
    contracts = SecopClient().fetch(departamento, sector, categoria, since, limit)
    summary = summarize(contracts)
    _render_table(summary)
    console.rule("Brief")
    console.print(narrate(summary, scope))


@app.command()
def watch(
    since: str = typer.Argument(..., help="Fecha de corte (YYYY-MM-DD): contratos nuevos desde aquí."),
    departamento: str = typer.Option(None),
    sector: str = typer.Option(None),
    categoria: str = typer.Option(None),
    limit: int = typer.Option(500),
) -> None:
    """Lista contratos nuevos desde una fecha — pensado para correr en cron."""
    contracts = SecopClient().fetch(departamento, sector, categoria, since, limit)
    if not contracts:
        console.print(f"Sin contratos nuevos desde {since}.")
        raise typer.Exit()
    table = Table(title=f"Nuevos desde {since} ({len(contracts)})")
    table.add_column("Fecha")
    table.add_column("Entidad")
    table.add_column("Proveedor")
    table.add_column("Valor COP", justify="right")
    for c in contracts[:50]:
        fecha = c.fecha_firma.date().isoformat() if c.fecha_firma else "—"
        table.add_row(fecha, c.entidad[:40], c.proveedor[:30], f"{c.valor:,.0f}")
    console.print(table)


def _scope(dep: str | None, sec: str | None, cat: str | None, since: str | None) -> str:
    parts = []
    if dep:
        parts.append(f"departamento={dep}")
    if sec:
        parts.append(f"sector={sec}")
    if cat:
        parts.append(f"categoría={cat}")
    if since:
        parts.append(f"desde={since}")
    return ", ".join(parts) or "nacional, sin filtro"


def _render_table(summary: Summary) -> None:
    table = Table(title="Resumen SECOP")
    table.add_column("Métrica")
    table.add_column("Valor", justify="right")
    table.add_row("Contratos", str(summary.count))
    table.add_row("Valor total COP", f"{summary.total_valor:,.0f}")
    table.add_row("Valor promedio COP", f"{summary.avg_valor:,.0f}")
    table.add_row("Valor mediano COP", f"{summary.median_valor:,.0f}")
    table.add_row("Pyme", f"{summary.pyme_count} ({summary.pyme_share:.0%})")
    table.add_row("Atípicos (valor alto)", str(len(summary.outliers)))
    console.print(table)


if __name__ == "__main__":
    app()
