from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, field_validator


def _to_float(value: str | float | None) -> float:
    if value in (None, "", "No Definido"):
        return 0.0
    return float(value)


def _to_bool(value: str | bool | None) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ("si", "sí", "true", "1")


class Contract(BaseModel):
    """One SECOP contract row, narrowed to the fields that drive intelligence.

    Field names are the human-facing ones; aliases map the raw SODA columns.
    """

    entidad: str = ""
    departamento: str = ""
    ciudad: str = ""
    sector: str = ""
    categoria: str = ""
    descripcion: str = ""
    modalidad: str = ""
    tipo: str = ""
    proveedor: str = ""
    es_pyme: bool = False
    valor: float = 0.0
    estado: str = ""
    fecha_firma: datetime | None = None
    url: str = ""

    @field_validator("valor", mode="before")
    @classmethod
    def _coerce_valor(cls, v: object) -> float:
        return _to_float(v)  # type: ignore[arg-type]

    @field_validator("es_pyme", mode="before")
    @classmethod
    def _coerce_pyme(cls, v: object) -> bool:
        return _to_bool(v)  # type: ignore[arg-type]

    @classmethod
    def from_record(cls, row: dict) -> Contract:
        url = ""
        proceso = row.get("urlproceso")
        if isinstance(proceso, dict):
            url = proceso.get("url", "")
        fecha = row.get("fecha_de_firma") or None
        return cls(
            entidad=row.get("nombre_entidad", ""),
            departamento=row.get("departamento", ""),
            ciudad=row.get("ciudad", ""),
            sector=row.get("sector", ""),
            categoria=row.get("codigo_de_categoria_principal", ""),
            descripcion=row.get("descripcion_del_proceso", ""),
            modalidad=row.get("modalidad_de_contratacion", ""),
            tipo=row.get("tipo_de_contrato", ""),
            proveedor=row.get("proveedor_adjudicado", ""),
            es_pyme=row.get("es_pyme", "No"),
            valor=row.get("valor_del_contrato", "0"),
            estado=row.get("estado_contrato", ""),
            fecha_firma=fecha,
            url=url,
        )
