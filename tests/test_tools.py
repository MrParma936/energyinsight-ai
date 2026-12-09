import httpx
from math import isclose
from unittest.mock import patch
from app.energy_api import Consumo
from app.tools import consultar_consumo, analisar_consumo


def test_classificacao():
    cenarios = [
        (0, 0, "normal"),
        (799.99, 79.999, "normal"),
        (800, 80, "atenção"),
        (999.99, 99.999, "atenção"),
        (1000, 100, "crítico")
    ]

    for consumo, percentual, situacao in cenarios:
        setor = Consumo(
            codigo="SET-001",
            nome="Setor de teste",
            categoria="Teste",
            consumo_kwh=consumo,
            limite_kwh=1000,
            unidade="kWh"
        )

        resultado = analisar_consumo(setor)

        assert isclose(resultado["percentual"], percentual)
        assert resultado["situacao"] == situacao

        print(
            f"Consumo: {consumo} kWh | "
            f"Percentual: {resultado['percentual']:.3f}% | "
            f"Esperado: {situacao} | "
            f"Obtido: {resultado['situacao']} | APROVADO"
        )


def test_timeout():
    with patch(
        "app.energy_api.httpx.get",
        side_effect=httpx.TimeoutException("Timeout simulado")
    ):
        resultado = consultar_consumo.invoke(
            {"codigo": "SET-001"}
        )

        assert resultado["ok"] is False
        assert resultado["erro"] == "timeout"

        print(resultado)


def test_dados_invalidos():
    resposta_simulada = httpx.Response(
        status_code=200,
        request=httpx.Request(
            "GET", "http://localhost:8000/consumo/SET-001"
        ),
        json={
            "codigo": "SET-001",
            "nome": "Produção industrial",
            "categoria": "Industrial",
            "consumo_kwh": -5,
            "limite_kwh": 1000,
            "unidade": "kWh"
        }
    )

    with patch(
        "app.energy_api.httpx.get",
        return_value=resposta_simulada
    ):
        resultado = consultar_consumo.invoke(
            {"codigo": "SET-001"}
        )

        assert resultado["ok"] is False
        assert resultado["erro"] == "dados_invalidos"

        print(resultado)


def test_json_malformado():
    resposta_simulada = httpx.Response(
        status_code=200,
        request=httpx.Request(
            "GET", "http://localhost:8000/consumo/SET-001"
        ),
        content='{"codigo": "SET-001",',
        headers={"Content-Type": "application/json"}
    )

    with patch(
        "app.energy_api.httpx.get",
        return_value=resposta_simulada
    ):
        resultado = consultar_consumo.invoke(
            {"codigo": "SET-001"}
        )

        assert resultado["ok"] is False
        assert resultado["erro"] == "dados_invalidos"

        print(resultado)


if __name__ == "__main__":
    print("\n--- TESTES DE CLASSIFICAÇÃO ---")
    test_classificacao()
    print("Testes de classificação aprovados.")

    print("\n--- TESTE DE TIMEOUT ---")
    test_timeout()
    print("Teste de timeout aprovado.")

    print("\n--- TESTE DE DADOS INVÁLIDOS ---")
    test_dados_invalidos()
    print("Teste de dados inválidos aprovado.")

    print("\n--- TESTE DE JSON MALFORMADO ---")
    test_json_malformado()
    print("Teste de JSON malformado aprovado.")