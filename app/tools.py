import httpx
from pydantic import ValidationError
from json import JSONDecodeError
from langchain.tools import tool
from app.energy_api import (
    Consumo,
    consultar_setor,
    listar_setores,
    CodigoInvalidoError
)


def analisar_consumo(setor: Consumo) -> dict:
    percentual = (setor.consumo_kwh / setor.limite_kwh) * 100

    if percentual < 80:
        situacao = "normal"
    elif percentual < 100:
        situacao = "atenção"
    else:
        situacao = "crítico"

    return {
        **setor.model_dump(),
        "percentual": percentual,
        "situacao": situacao
    }


def tratar_erro(erro: Exception) -> dict:
    if isinstance(erro, CodigoInvalidoError):
        return {
            "ok": False,
            "erro": "codigo_invalido",
            "mensagem": str(erro)
        }

    if isinstance(erro, httpx.HTTPStatusError):
        status = erro.response.status_code

        if status == 404:
            return {
                "ok": False,
                "erro": "recurso_nao_encontrado",
                "mensagem": "Recurso não encontrado."
            }

        if status == 503:
            return {
                "ok": False,
                "erro": "servico_indisponivel",
                "mensagem": "Serviço temporariamente indisponível."
            }

        return {
            "ok": False,
            "erro": "erro_http",
            "mensagem": "A API retornou um erro durante a consulta.",
            "status_code": status
        }

    if isinstance(erro, httpx.TimeoutException):
        return {
            "ok": False,
            "erro": "timeout",
            "mensagem": "A API excedeu o tempo limite de resposta."
        }

    if isinstance(erro, httpx.RequestError):
        return {
            "ok": False,
            "erro": "falha_comunicacao",
            "mensagem": "Não foi possível comunicar-se com a API de consumo energético."
        }

    if isinstance(erro, (ValidationError, JSONDecodeError)):
        return {
            "ok": False,
            "erro": "dados_invalidos",
            "mensagem": "A API retornou dados em formato inválido."
        }

    raise erro


@tool
def consultar_consumo(codigo: str) -> dict:
    """
    Consulta e analisa o consumo energético de um setor pelo código.
    Utilize códigos no formato SET-XXX, em que XXX são três dígitos.
    Retorna os dados do setor, o percentual de utilização do limite
    e a classificação do consumo.
    Os dados são referentes a novembro de 2026.
    """
    try:
        setor = consultar_setor(codigo)

        return {
            "ok": True,
            **analisar_consumo(setor)
        }

    except (
        CodigoInvalidoError,
        httpx.HTTPStatusError,
        httpx.RequestError,
        ValidationError,
        JSONDecodeError
    ) as erro:
        resultado = tratar_erro(erro)

        if resultado["erro"] == "recurso_nao_encontrado":
            resultado["erro"] = "setor_nao_encontrado"
            resultado["mensagem"] = "Setor não encontrado."
            resultado["codigo"] = codigo

        return resultado


@tool
def listar_consumo() -> dict:
    """
    Consulta e analisa o consumo energético de todos os setores.
    Utilize para análises gerais, identificação de setores em
    situação de atenção ou crítica e consultas por nome ou categoria
    quando o código do setor não for informado.
    Não utilize para consultas de setores específicos quando nenhuma
    informação de identificação tiver sido fornecida.
    Os dados são referentes a novembro de 2026.
    """
    try:
        resultado = listar_setores()

        setores_analisados = [
            analisar_consumo(setor)
            for setor in resultado.itens
        ]

        resumo = {
            "normal": 0,
            "atenção": 0,
            "crítico": 0
        }

        for setor in setores_analisados:
            resumo[setor["situacao"]] += 1

        resumo["exigem_atencao"] = (
            resumo["atenção"] + resumo["crítico"]
        )

        return {
            "ok": True,
            "total": resultado.total,
            "resumo": resumo,
            "setores": setores_analisados
        }

    except (
        httpx.HTTPStatusError,
        httpx.RequestError,
        ValidationError,
        JSONDecodeError
    ) as erro:
        return tratar_erro(erro)


if __name__ == "__main__":
    print("--- CONSULTA INDIVIDUAL ---")
    print(consultar_consumo.invoke({"codigo": "SET-001"}))

    print("\n--- ANÁLISE GERAL ---")
    print(listar_consumo.invoke({}))