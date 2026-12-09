from langchain.messages import ToolMessage
from app.agent import executar_agente


def executar_cenario(pergunta: str, esperado: str = ""):
    saida = executar_agente(pergunta)

    ferramentas = [
        mensagem
        for mensagem in saida["messages"]
        if isinstance(mensagem, ToolMessage)
    ]

    print("=" * 70)
    print("PERGUNTA:", pergunta)

    if esperado:
        print("\nRESULTADO ESPERADO:")
        print(esperado)

    print("\nFERRAMENTAS EXECUTADAS:", len(ferramentas))

    for ferramenta in ferramentas:
        print("\nFerramenta:", ferramenta.name)
        print("Retorno:", ferramenta.content)

    print("\nRESPOSTA FINAL:")
    print(saida["messages"][-1].content)
    print("=" * 70)


if __name__ == "__main__":
    print("\nT01 - SETOR EXISTENTE")
    executar_cenario(
        "Analise o consumo energético do setor SET-001 "
        "em relação ao seu limite.",
        "Uma chamada à ferramenta consultar_consumo. "
        "Consumo de 920 kWh, limite de 1000 kWh, "
        "percentual de 92% e situação de atenção."
    )

    print("\nT02 - SETOR INEXISTENTE")
    executar_cenario(
        "Como está o consumo energético do setor SET-999?",
        "Uma chamada à ferramenta consultar_consumo. "
        "Informar que o setor não foi encontrado, "
        "sem inventar dados ou repetir a consulta."
    )

    print("\nT03 - PERGUNTA CONCEITUAL")
    executar_cenario(
        "Qual é a diferença entre potência elétrica (kW) "
        "e consumo de energia elétrica (kWh)?",
        "Explicar corretamente a diferença entre potência "
        "e energia consumida, sem executar ferramentas."
    )