from fastapi import FastAPI, HTTPException
from openai import APIConnectionError, APITimeoutError, APIError
import logging
from app.schemas import ChatRequest, ChatResponse
from app.agent import executar_agente

logger = logging.getLogger(__name__)

app = FastAPI(
    title="EnergyInsight AI",
    description="Agente de IA para consulta e análise de consumo energético.",
    version="1.0.0"
)


@app.get("/health", summary="Verifica a disponibilidade da API")
def health():
    return {
        "status": "ok",
        "service": "energyinsight-ai",
        "version": "1.0.0"
    }


@app.post(
    "/chat",
    response_model=ChatResponse,
    summary="Envia uma pergunta ao agente de consumo energético"
)
def chat(request: ChatRequest):
    try:
        saida = executar_agente(request.pergunta)
        resposta = saida["messages"][-1].content

        return ChatResponse(resposta=resposta)

    except APITimeoutError:
        raise HTTPException(
            status_code=504,
            detail="O serviço de IA excedeu o tempo limite de resposta."
        )

    except APIConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Não foi possível comunicar-se com o serviço de IA."
        )

    except APIError:
        logger.exception("Falha no provedor do LLM.")
        raise HTTPException(
            status_code=502,
            detail="Ocorreu uma falha no serviço de IA."
        )

    except Exception:
        logger.exception("Falha inesperada na execução do agente.")
        raise HTTPException(
            status_code=500,
            detail="Ocorreu um erro interno na execução do agente."
        )