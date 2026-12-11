from unittest.mock import patch
from fastapi.testclient import TestClient
from openai import APITimeoutError, APIConnectionError, APIError
import httpx

from app.main import app


client = TestClient(app)


def test_llm_timeout():
    with patch(
        "app.main.executar_agente",
        side_effect=APITimeoutError(
            request=httpx.Request(
                "POST",
                "https://api.openai.com/v1/chat/completions"
            )
        )
    ):
        resposta = client.post(
            "/chat",
            json={"pergunta": "Como está o consumo energético do SET-001?"}
        )

        assert resposta.status_code == 504

        assert resposta.json()["detail"] == (
            "O serviço de IA excedeu o tempo limite de resposta."
        )

        print(resposta.status_code)
        print(resposta.json())

def test_llm_connection_error():
    with patch(
        "app.main.executar_agente",
        side_effect=APIConnectionError(
            request=httpx.Request(
                "POST",
                "https://api.openai.com/v1/chat/completions"
            )
        )
    ):
        resposta = client.post(
            "/chat",
            json={"pergunta": "Como está o consumo energético do SET-001?"}
        )

        assert resposta.status_code == 503
        assert resposta.json()["detail"] == (
            "Não foi possível comunicar-se com o serviço de IA."
        )

        print(resposta.status_code)
        print(resposta.json())

def test_llm_api_error():
    with patch(
        "app.main.executar_agente",
        side_effect=APIError(
            message="Falha simulada no provedor",
            request=httpx.Request(
                "POST",
                "https://api.openai.com/v1/chat/completions"
            ),
            body=None
        )
    ):
        resposta = client.post(
            "/chat",
            json={"pergunta": "Como está o consumo energético do SET-001?"}
        )

        assert resposta.status_code == 502
        assert resposta.json()["detail"] == (
            "Ocorreu uma falha no serviço de IA."
        )

        print(resposta.status_code)
        print(resposta.json())

def test_erro_interno():
    with patch(
        "app.main.executar_agente",
        side_effect=RuntimeError("Erro interno simulado")
    ):
        resposta = client.post(
            "/chat",
            json={"pergunta": "Como está o consumo energético do SET-001?"}
        )

        assert resposta.status_code == 500
        assert resposta.json()["detail"] == (
            "Ocorreu um erro interno na execução do agente."
        )

        print(resposta.status_code)
        print(resposta.json())

if __name__ == "__main__":
    test_llm_timeout()
    print("Teste de timeout do LLM aprovado.")

    test_llm_connection_error()
    print("Teste de falha de comunicação aprovado.")

    test_llm_api_error()
    print("Teste de falha do provedor aprovado.")

    test_erro_interno()
    print("Teste de erro interno aprovado.")