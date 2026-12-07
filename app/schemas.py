from pydantic import BaseModel, Field, ConfigDict


class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    pergunta: str = Field(
        min_length=1,
        max_length=2000
    )


class ChatResponse(BaseModel):
    resposta: str

