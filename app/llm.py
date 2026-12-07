import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

modelo = init_chat_model(
    os.environ["CHAT_MODEL"],
    reasoning_effort="none",
    use_responses_api=False
)

if __name__ == "__main__":
    resposta = modelo.invoke(
        "Explique brevemente o que é consumo energético."
    )
    print(resposta.content)