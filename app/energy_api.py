import os
import re
import httpx
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

ENERGY_API_URL = os.environ["ENERGY_API_URL"]


class CodigoInvalidoError(ValueError):
    pass


class Consumo(BaseModel):
    codigo: str = Field(pattern=r"^SET-[0-9]{3}$")
    nome: str = Field(min_length=1)
    categoria: str = Field(min_length=1)
    consumo_kwh: float = Field(
        ge=0, strict=True, allow_inf_nan=False
    )
    limite_kwh: float = Field(
        gt=0, strict=True, allow_inf_nan=False
    )
    unidade: Literal["kWh"]


class ListaConsumo(BaseModel):
    total: int = Field(ge=0, strict=True)
    itens: list[Consumo]


def consultar_setor(codigo: str) -> Consumo:
    codigo = codigo.strip().upper()

    if not re.fullmatch(r"SET-[0-9]{3}", codigo):
        raise CodigoInvalidoError(
            "Código inválido. Utilize o formato SET-XXX."
        )

    resposta = httpx.get(
        f"{ENERGY_API_URL}/consumo/{codigo}",
        timeout=10.0
    )

    resposta.raise_for_status()

    return Consumo.model_validate(resposta.json())


def listar_setores() -> ListaConsumo:
    resposta = httpx.get(
        f"{ENERGY_API_URL}/consumo",
        timeout=10.0
    )

    resposta.raise_for_status()

    return ListaConsumo.model_validate(resposta.json())


if __name__ == "__main__":
    setor = consultar_setor("SET-001")
    print(setor.model_dump())

    resultado = listar_setores()
    print("Total:", resultado.total)

    for setor in resultado.itens:
        print(setor.codigo, setor.nome)