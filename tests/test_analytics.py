from secop_intel.analytics import summarize, top_providers, value_outliers
from secop_intel.models import Contract


def make_contract(
    proveedor: str, valor: float, pyme: bool = False, modalidad: str = "Directa"
) -> Contract:
    return Contract(proveedor=proveedor, valor=valor, es_pyme=pyme, modalidad=modalidad)


def test_summary_basic_counts():
    contracts = [
        make_contract("A", 100, pyme=True),
        make_contract("B", 200),
        make_contract("A", 300),
    ]
    s = summarize(contracts)
    assert s.count == 3
    assert s.total_valor == 600
    assert s.median_valor == 200
    assert s.pyme_count == 1
    assert round(s.pyme_share, 2) == 0.33


def test_empty_is_zeroed():
    s = summarize([])
    assert s.count == 0
    assert s.total_valor == 0.0
    assert s.outliers == []


def test_top_providers_ranks_by_total_value():
    contracts = [make_contract("A", 100), make_contract("B", 500), make_contract("A", 100)]
    top = top_providers(contracts, n=2)
    assert top[0].proveedor == "B"
    assert top[1].proveedor == "A"
    assert top[1].count == 2


def test_value_outliers_flags_extreme():
    contracts = [make_contract("x", 100) for _ in range(9)] + [make_contract("whale", 100_000)]
    out = value_outliers(contracts, z=2.0)
    assert len(out) == 1
    assert out[0].proveedor == "whale"


def test_no_outliers_when_uniform():
    contracts = [make_contract("x", 100) for _ in range(5)]
    assert value_outliers(contracts) == []


def test_pyme_coercion_from_raw_string():
    assert Contract.from_record({"es_pyme": "Si"}).es_pyme is True
    assert Contract.from_record({"es_pyme": "No"}).es_pyme is False


def test_valor_coercion_handles_blank():
    assert Contract.from_record({"valor_del_contrato": ""}).valor == 0.0
    assert Contract.from_record({"valor_del_contrato": "2500"}).valor == 2500.0
