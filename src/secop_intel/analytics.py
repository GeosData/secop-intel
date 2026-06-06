from __future__ import annotations

import statistics
from collections import defaultdict
from dataclasses import dataclass, field

from .models import Contract


@dataclass
class ProviderStat:
    proveedor: str
    count: int
    total_valor: float


@dataclass
class GroupStat:
    label: str
    count: int
    total_valor: float


@dataclass
class Summary:
    count: int
    total_valor: float
    avg_valor: float
    median_valor: float
    pyme_count: int
    pyme_share: float
    top_providers: list[ProviderStat] = field(default_factory=list)
    by_modalidad: list[GroupStat] = field(default_factory=list)
    by_categoria: list[GroupStat] = field(default_factory=list)
    outliers: list[Contract] = field(default_factory=list)


def summarize(contracts: list[Contract], top_n: int = 5, outlier_z: float = 2.0) -> Summary:
    if not contracts:
        return Summary(0, 0.0, 0.0, 0.0, 0, 0.0)
    valores = [c.valor for c in contracts]
    pyme = sum(1 for c in contracts if c.es_pyme)
    return Summary(
        count=len(contracts),
        total_valor=sum(valores),
        avg_valor=statistics.mean(valores),
        median_valor=statistics.median(valores),
        pyme_count=pyme,
        pyme_share=pyme / len(contracts),
        top_providers=top_providers(contracts, top_n),
        by_modalidad=_group_by(contracts, lambda c: c.modalidad),
        by_categoria=_group_by(contracts, lambda c: c.categoria),
        outliers=value_outliers(contracts, outlier_z),
    )


def top_providers(contracts: list[Contract], n: int = 5) -> list[ProviderStat]:
    counts: dict[str, list[float]] = defaultdict(list)
    for c in contracts:
        if c.proveedor:
            counts[c.proveedor].append(c.valor)
    stats = [ProviderStat(p, len(v), sum(v)) for p, v in counts.items()]
    stats.sort(key=lambda s: (s.total_valor, s.count), reverse=True)
    return stats[:n]


def value_outliers(contracts: list[Contract], z: float = 2.0) -> list[Contract]:
    valores = [c.valor for c in contracts]
    if len(valores) < 2:
        return []
    mean = statistics.mean(valores)
    std = statistics.pstdev(valores)
    if std == 0:
        return []
    threshold = mean + z * std
    flagged = [c for c in contracts if c.valor > threshold]
    flagged.sort(key=lambda c: c.valor, reverse=True)
    return flagged


def _group_by(contracts: list[Contract], key) -> list[GroupStat]:
    buckets: dict[str, list[float]] = defaultdict(list)
    for c in contracts:
        buckets[key(c) or "(sin dato)"].append(c.valor)
    groups = [GroupStat(label, len(v), sum(v)) for label, v in buckets.items()]
    groups.sort(key=lambda g: g.total_valor, reverse=True)
    return groups
