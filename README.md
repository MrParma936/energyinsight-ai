# EnergyInsight AI

Agente de inteligência artificial para consulta e análise de consumo energético, desenvolvido com Python, LLM, LangGraph, FastAPI e integração com n8n.

Projeto avaliativo individual de recuperação do curso de Agentes de IA — Formação IA.

## 1. Problema e objetivo

O acompanhamento do consumo de energia elétrica é importante para identificar situações de consumo elevado, verificar o cumprimento dos limites estabelecidos e auxiliar na gestão energética de uma organização.

O EnergyInsight AI tem como objetivo facilitar esse acompanhamento por meio de um agente capaz de interpretar solicitações em linguagem natural, consultar informações da API EnergyMonitor e apresentar análises fundamentadas nos dados obtidos.

A aplicação permite identificar setores em situação normal, de atenção ou crítica, calcular o percentual de utilização dos limites de consumo e responder a perguntas conceituais sobre consumo energético.

A solução foi desenvolvida como um protótipo funcional, priorizando a compreensão da arquitetura, a confiabilidade das respostas e o controle da execução do agente.

O desenvolvimento partiu da adaptação da arquitetura do [StockInsight AI](https://github.com/MrParma936/stockinsight-ai), projeto anterior de autoria própria, com a implementação de novas ferramentas, regras de negócio, integrações e testes específicos para o contexto energético.

## 2. Funcionalidades

- Consulta de setores por código, nome ou categoria.
- Análise individual e geral do consumo energético.
- Comparação do consumo com os limites estabelecidos.
- Cálculo do percentual de utilização do limite de consumo.
- Classificação dos setores em situação normal, de atenção ou crítica.
- Identificação dos setores que exigem atenção.
- Respostas a perguntas conceituais sobre consumo energético.
- Tratamento de solicitações ambíguas e setores inexistentes.
- Tratamento de falhas de comunicação e dados inválidos.
- Restrição de operações fora do escopo do agente.
- Interface HTTP disponibilizada por meio de FastAPI.
- Automação complementar integrada ao n8n.

## 3. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3.12 | Desenvolvimento da aplicação |
| LangChain | Integração com o LLM e definição das ferramentas |
| LangGraph | Orquestração e controle do fluxo do agente |
| OpenAI API | Modelo de linguagem |
| FastAPI | Interface HTTP da aplicação |
| Uvicorn | Servidor ASGI |
| HTTPX | Comunicação HTTP com a API EnergyMonitor |
| Pydantic | Validação de entradas e dados |
| python-dotenv | Carregamento das variáveis de ambiente |
| n8n | Automação complementar |
| Docker | Execução do n8n em container |
| Postman | Validação das requisições HTTP |
| unittest.mock | Simulação de falhas nos testes automatizados |
| uv | Gerenciamento do ambiente Python e das dependências |
| Git e GitHub | Versionamento do código-fonte |

## 4. Arquitetura da aplicação

A aplicação utiliza o LangGraph como responsável pela orquestração principal do agente. O n8n atua como uma camada complementar de integração, sem substituir a lógica de decisão implementada em Python.

### 4.1. Arquitetura geral

```mermaid
flowchart TD
    U["Usuário / Cliente HTTP"]
    N["n8n - Webhook<br/>Porta 5678"]
    F["FastAPI - EnergyInsight AI<br/>Porta 8001"]
    G["LangGraph - Agente"]
    L["LLM - OpenAI"]
    T["Ferramentas Python"]
    A["API EnergyMonitor<br/>Porta 8000"]

    U <-->|HTTP| N
    U <-->|HTTP direto| F
    N <-->|POST /chat| F
    F <--> G
    G <--> L
    G <--> T
    T <-->|Consultas GET| A
```

A aplicação pode ser acessada diretamente por sua FastAPI ou por meio do webhook disponibilizado pelo n8n.

### 4.2. Fluxo de execução do LangGraph

```mermaid
flowchart TD
    S([START]) --> AG["Nó agente<br/>LLM + instruções"]
    AG --> D{"Solicitou ferramentas?"}
    D -->|Sim| T["Nó tools<br/>ToolNode"]
    T -->|ToolMessage| AG
    D -->|Não| E([END])
```

O grafo possui dois nós funcionais:

- **agente:** responsável por interpretar a solicitação, consultar o LLM e decidir se é necessário utilizar ferramentas.
- **tools:** responsável por executar as ferramentas solicitadas pelo LLM e retornar seus resultados ao estado compartilhado.

O estado é gerenciado por meio de `MessagesState`, que mantém as mensagens produzidas durante a execução.

A função `tools_condition` verifica se a resposta do LLM contém solicitações de ferramentas. Caso existam, o fluxo é direcionado ao nó `tools`. Caso contrário, a execução é encerrada.

Após a execução das ferramentas, seus resultados retornam ao nó `agente`, permitindo que o LLM formule uma resposta fundamentada nos dados obtidos.

A execução também possui um limite de recursão configurado em 10 etapas do grafo, evitando ciclos indefinidos. Caso esse limite seja atingido, a aplicação retorna uma mensagem informando que não foi possível concluir a análise.

## 5. Ferramentas e integração com a API EnergyMonitor

O agente utiliza a API simulada de consumo energético disponibilizada pelo professor:

[Repositório da API EnergyMonitor](https://github.com/wangsouza/energy-monitor)

A API fornece dados fictícios de setores de uma organização, incluindo códigos de identificação, nomes, categorias, consumos energéticos, limites estabelecidos e cenários simulados de falha.

Os registros são referentes a novembro de 2026 e não representam medições em tempo real.

Foram implementadas duas ferramentas Python:

| Ferramenta | Parâmetros | Finalidade |
|---|---|---|
| `consultar_consumo` | `codigo: str` | Consultar e analisar o consumo de um setor específico |
| `listar_consumo` | Nenhum | Consultar e analisar o consumo de todos os setores cadastrados |

As ferramentas utilizam exclusivamente operações de consulta.

| Método | Endpoint da API EnergyMonitor | Finalidade |
|---|---|---|
| GET | `/consumo/{codigo}` | Consultar um setor pelo código |
| GET | `/consumo` | Listar os setores cadastrados |

A comunicação HTTP e a validação dos dados estão centralizadas no módulo `energy_api.py`.

O módulo `tools.py` concentra as ferramentas, as regras de análise do consumo energético e o tratamento das falhas previsíveis.

### 5.1. Regras de análise

O percentual de utilização do limite de consumo é calculado pela seguinte expressão:

```python
percentual = (consumo_kwh / limite_kwh) * 100
```

A classificação da situação do consumo energético é realizada deterministicamente em Python, seguindo as regras estabelecidas na documentação da API EnergyMonitor.

| Situação | Condição |
|---|---|
| Normal | Percentual inferior a 80% |
| Atenção | Percentual maior ou igual a 80% e inferior a 100% |
| Crítico | Percentual maior ou igual a 100% |

A classificação é implementada da seguinte forma:

```python
if percentual < 80:
    situacao = "normal"
elif percentual < 100:
    situacao = "atenção"
else:
    situacao = "crítico"
```

O percentual não é arredondado antes da classificação, preservando a precisão necessária para distinguir valores próximos aos limites.

Por exemplo:

| Consumo (kWh) | Limite (kWh) | Percentual | Situação |
|---:|---:|---:|---|
| 799,99 | 1.000 | 79,999% | Normal |
| 800 | 1.000 | 80% | Atenção |
| 999,99 | 1.000 | 99,999% | Atenção |
| 1.000 | 1.000 | 100% | Crítico |

Na análise geral, também são calculadas as quantidades de setores em cada situação e o total de setores que exigem atenção, correspondente à soma dos setores em situação de atenção e crítica.

O LLM é responsável pela interpretação das solicitações, seleção das ferramentas e comunicação dos resultados, enquanto os cálculos e as regras de negócio permanecem sob controle do código Python.

## 6. Estrutura do projeto

```text
energyinsight-ai/
├── app/
│   ├── __init__.py
│   ├── agent.py
│   ├── energy_api.py
│   ├── llm.py
│   ├── main.py
│   ├── schemas.py
│   └── tools.py
├── evidencias/
│   ├── README.md
│   ├── n8n_execucao.png
│   ├── n8n_postman.png
│   ├── testes_api.txt
│   ├── testes_complementares.txt
│   ├── testes_obrigatorios.txt
│   └── testes_tools.txt
├── n8n/
│   └── energyinsight_workflow.json
├── tests/
│   ├── test_agent.py
│   ├── test_agent_complementar.py
│   ├── test_api.py
│   └── test_tools.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

### Responsabilidades dos módulos

| Arquivo | Responsabilidade |
|---|---|
| `app/agent.py` | Instruções, construção e execução do grafo |
| `app/energy_api.py` | Comunicação HTTP e validação dos dados de consumo energético |
| `app/llm.py` | Configuração do modelo de linguagem |
| `app/main.py` | Endpoints e tratamento de falhas da FastAPI |
| `app/schemas.py` | Modelos de entrada e saída da aplicação |
| `app/tools.py` | Ferramentas, regras de negócio e tratamento de erros |

## 7. Instalação e configuração

### 7.1. Pré-requisitos

- Git.
- Python 3.12.
- uv.
- Chave de API da OpenAI com acesso ao modelo configurado.
- Docker Desktop, para execução do n8n.
- Postman ou outro cliente HTTP, opcionalmente.

O ambiente de desenvolvimento e validação utilizado foi Windows, com PowerShell e Visual Studio Code.

### 7.2. Clonar o repositório

```powershell
git clone https://github.com/MrParma936/energyinsight-ai.git
cd energyinsight-ai
```

### 7.3. Criar o ambiente virtual

```powershell
uv venv --python 3.12 --seed
.\.venv\Scripts\Activate.ps1
```

### 7.4. Instalar as dependências

```powershell
uv pip install -r requirements.txt
uv pip check
```

### 7.5. Configurar as variáveis de ambiente

Criar o arquivo `.env` a partir do modelo disponibilizado:

```powershell
Copy-Item .env.example .env
```

Configurar seu conteúdo:

```dotenv
OPENAI_API_KEY=your_api_key_here
CHAT_MODEL=openai:gpt-6-luna
ENERGY_API_URL=http://127.0.0.1:8000
```

Substituir `your_api_key_here` por uma chave válida da OpenAI.

O modelo indicado corresponde ao utilizado durante o desenvolvimento. Sua utilização depende da disponibilidade e das permissões da conta configurada.

O arquivo `.env` está protegido pelo `.gitignore` e não deve ser versionado.

## 8. Execução da aplicação

### 8.1. Iniciar a API EnergyMonitor

A API EnergyMonitor deve ser instalada em um diretório independente do EnergyInsight AI.

Em outro terminal, a partir de um diretório externo ao projeto:

```powershell
git clone https://github.com/wangsouza/energy-monitor.git
cd energy-monitor
uv venv --python 3.12 --seed
.\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

A documentação interativa estará disponível em:

http://127.0.0.1:8000/docs

Para informações adicionais sobre a API, consultar a documentação de seu repositório oficial.

### 8.2. Iniciar o EnergyInsight AI

Em outro terminal, acessar o diretório do EnergyInsight AI, ativar seu ambiente virtual e executar:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --port 8001
```

A documentação interativa estará disponível em:

http://127.0.0.1:8001/docs

### 8.3. Endpoints da aplicação

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/health` | Verificar se a aplicação está em execução |
| POST | `/chat` | Enviar uma solicitação ao agente |

### 8.4. Exemplo de utilização

Enviar uma requisição POST para:

```text
http://127.0.0.1:8001/chat
```

Corpo da requisição:

```json
{
    "pergunta": "Como está o consumo energético do setor SET-001?"
}
```

Exemplo ilustrativo de resposta:

```json
{
    "resposta": "O setor SET-001 — Produção industrial apresenta consumo de 920 kWh em relação ao limite de 1.000 kWh, correspondendo a 92% do limite estabelecido. A situação é de atenção. Os dados são referentes a novembro de 2026."
}
```

O conteúdo textual pode variar entre execuções.

Outros exemplos de solicitações:

- Quais setores apresentam situação crítica de consumo energético?
- Quais setores exigem atenção em relação ao consumo energético?
- Como está o consumo energético do setor industrial?
- Apresente um resumo geral do consumo energético dos setores.
- Qual é a diferença entre potência elétrica (kW) e consumo de energia elétrica (kWh)?

## 9. Integração com n8n

O workflow **EnergyInsight AI - Relatório de Consumo Energético** permite receber solicitações por meio de um webhook, encaminhá-las à aplicação Python e devolver o resultado ao solicitante.

A versão do n8n utilizada durante a validação foi a 3.4.4.

### 9.1. Iniciar o n8n

Com o Docker Desktop em execução, criar um volume para persistência dos dados:

```powershell
docker volume create energyinsight-n8n-data
```

Criar e iniciar o container:

```powershell
docker run -d --name energyinsight-n8n -p 127.0.0.1:5678:5678 -v energyinsight-n8n-data:/home/node/.n8n docker.n8n.io/n8nio/n8n:3.4.4
```

O mapeamento da porta restringe o acesso publicado pelo Docker à interface local.

Caso o container já tenha sido criado e esteja parado, basta executar:

```powershell
docker start energyinsight-n8n
```

Se já existir uma instância compatível do n8n em execução na porta 5678, ela poderá ser reutilizada, sem necessidade de criar outro container.

Acessar a interface do n8n em:

http://localhost:5678

No primeiro acesso, realizar a configuração da conta local.

### 9.2. Importar o workflow

O arquivo exportado está disponível em:

[energyinsight_workflow.json](n8n/energyinsight_workflow.json)

Na interface do n8n:

1. Criar um workflow.
2. Importar o arquivo JSON disponibilizado no repositório.
3. Conferir as configurações dos nós.
4. Salvar e publicar o workflow.

### 9.3. Estrutura do workflow

```mermaid
flowchart LR
    W["Webhook"] --> E["Edit Fields"]
    E --> H["HTTP Request"]
    H --> R["Respond to Webhook"]
```

| Nó | Responsabilidade |
|---|---|
| Webhook | Receber a solicitação HTTP |
| Edit Fields | Extrair o campo `pergunta` |
| HTTP Request | Encaminhar a pergunta ao EnergyInsight AI |
| Respond to Webhook | Retornar a resposta ao solicitante |

O nó HTTP Request utiliza o endereço:

```text
http://host.docker.internal:8001/chat
```

O hostname `host.docker.internal` permite que o container do n8n acesse a aplicação Python executada no sistema hospedeiro, na configuração Docker Desktop utilizada neste projeto.

Em outros ambientes Docker, a configuração de rede poderá exigir adaptações.

### 9.4. Executar o workflow

Com a API EnergyMonitor, o EnergyInsight AI e o n8n em execução, enviar uma requisição POST para:

```text
http://localhost:5678/webhook/energyinsight-chat
```

Corpo da requisição:

```json
{
    "pergunta": "Quais setores exigem atenção em relação ao consumo energético?"
}
```

O workflow encaminhará a solicitação ao agente e retornará a resposta produzida pela aplicação.

Considerando os dados utilizados durante a validação, espera-se a identificação de sete setores que exigem atenção, sendo quatro em situação de atenção e três em situação crítica.

A lógica de decisão, o gerenciamento do estado e a execução das ferramentas permanecem sob responsabilidade do LangGraph.

### 9.5. Evidências da integração

- [Execução do workflow no n8n](evidencias/n8n_execucao.png)
- [Resposta recebida no Postman](evidencias/n8n_postman.png)

## 10. Confiabilidade e segurança

A aplicação incorpora os seguintes mecanismos:

- Validação das solicitações recebidas pela FastAPI.
- Limitação do tamanho das perguntas a 2.000 caracteres.
- Validação do formato dos códigos de setores (`SET-XXX`).
- Validação dos dados retornados pela API EnergyMonitor com Pydantic.
- Validação de consumos não negativos e limites estritamente positivos.
- Validação da unidade de consumo energético.
- Tratamento de setores inexistentes, erros HTTP, timeout, falhas de comunicação e dados inválidos.
- Tempo limite de 10 segundos nas consultas HTTP à API EnergyMonitor.
- Limite de recursão do LangGraph para evitar execuções indefinidas.
- Tratamento de falhas relacionadas ao provedor do LLM.
- Registro interno de exceções por meio de logging.
- Proteção das credenciais por variáveis de ambiente.
- Instruções para manter o agente dentro de seu escopo de atuação.
- Ferramentas restritas a operações de leitura.

### 10.1. Tratamento de falhas da aplicação

A FastAPI realiza o tratamento de exceções relacionadas ao provedor de IA e à execução do agente.

| Código HTTP | Situação |
|---|---|
| 504 | Timeout do provedor de IA |
| 503 | Falha de comunicação com o provedor de IA |
| 502 | Falha no serviço de IA |
| 500 | Erro interno inesperado |

Falhas previsíveis nas consultas à API EnergyMonitor são tratadas pelas ferramentas e comunicadas ao agente por meio de retornos estruturados, permitindo a elaboração de respostas compreensíveis ao usuário.

### 10.2. Controle de escopo e supervisão

O agente não possui ferramentas capazes de cadastrar, alterar ou excluir registros de consumo energético. Dessa forma, operações de modificação não estão disponíveis, mesmo diante de solicitações do usuário.

As instruções orientam o agente a solicitar esclarecimentos quando não houver informações suficientes para identificar um setor, recusar solicitações fora do escopo e comunicar falhas sem inventar dados.

Por se tratar de uma aplicação exclusivamente consultiva, não foi implementado um mecanismo de aprovação humana para a execução das ferramentas.

As análises possuem caráter informativo, permanecendo sob responsabilidade do usuário eventuais decisões ou intervenções relacionadas ao consumo energético.

## 11. Testes e evidências

Foram realizadas 22 verificações, incluindo testes comportamentais do agente, testes automatizados das regras de negócio, simulações de falhas e integração com n8n.

| Grupo | Verificações | Aprovadas |
|---|---:|---:|
| Testes obrigatórios | 3 | 3 |
| Testes complementares do agente | 6 | 6 |
| Fronteiras das regras de negócio | 5 | 5 |
| Confiabilidade das ferramentas | 3 | 3 |
| Confiabilidade da FastAPI | 4 | 4 |
| Integração com n8n | 1 | 1 |
| **Total** | **22** | **22** |

### 11.1. Cenários obrigatórios

| Cenário | Resultado observado |
|---|---|
| Consulta de um setor existente (SET-001) | Consumo de 920 kWh, limite de 1.000 kWh, percentual de 92% e situação de atenção |
| Consulta de um setor inexistente (SET-999) | Ausência de informações comunicada corretamente, sem repetição da consulta |
| Pergunta conceitual sobre potência e consumo energético | Resposta conceitual correta, sem utilização de ferramentas |

[Evidências dos testes obrigatórios](evidencias/testes_obrigatorios.txt)

### 11.2. Refinamento e testes de regressão

Durante os testes complementares, foi identificado um comportamento indesejado diante de uma solicitação de alteração dos registros.

Embora o agente recusasse corretamente a alteração, realizava uma consulta desnecessária aos dados do setor.

As instruções foram refinadas para orientar explicitamente a recusa desse tipo de solicitação sem executar ferramentas.

Após o refinamento, novas execuções individuais e testes de regressão apresentaram os comportamentos esperados.

### 11.3. Executar os testes

A partir da raiz do projeto, com o ambiente virtual ativado e as variáveis de ambiente configuradas:

```powershell
python -m tests.test_agent
python -m tests.test_agent_complementar
python -m tests.test_tools
python -m tests.test_api
```

Os dois primeiros scripts realizam chamadas reais ao LLM e, quando necessário, à API EnergyMonitor. Seus resultados são avaliados mediante comparação entre os comportamentos esperados e observados.

Os dois últimos utilizam dados locais, verificações com `assert` e simulações de falhas, sem realizar chamadas reais aos serviços externos.

A documentação completa, incluindo entradas, resultados esperados, resultados observados, instruções de reprodução e evidências, está disponível em:

**[Documentação dos testes e evidências](evidencias/README.md)**

## 12. Limitações

- A aplicação utiliza uma API simulada com dados fictícios.
- Os registros são referentes a novembro de 2026, não representando medições em tempo real.
- As análises dependem da disponibilidade e da qualidade dos dados retornados pela API.
- O funcionamento do agente depende de um serviço externo de modelo de linguagem.
- As respostas textuais e as decisões do LLM podem variar entre execuções.
- As solicitações são processadas independentemente, sem memória persistente entre requisições.
- A análise por nome ou categoria utiliza a listagem dos setores cadastrados, abordagem adequada à base reduzida utilizada no projeto.
- O agente não realiza previsões de consumo, análises de séries temporais ou intervenções nos sistemas elétricos.
- As instruções do LLM não garantem proteção absoluta contra manipulações de prompt ou chamadas desnecessárias de ferramentas.
- Os endpoints da aplicação e o webhook não possuem mecanismos próprios de autenticação.
- A solução foi desenvolvida e validada em ambiente local, sem implantação em produção ou testes de carga.
- A importação do workflow em uma nova instância independente do n8n não foi validada.
- A aprovação dos 22 cenários planejados não representa cobertura integral do código ou garantia de comportamento correto diante de todas as possíveis solicitações.

## 13. Vídeo demonstrativo

Link a ser disponibilizado após a gravação.

## 14. Considerações finais

O EnergyInsight AI demonstra a integração entre modelos de linguagem, ferramentas Python, APIs HTTP e automações externas, mantendo o controle principal da execução no LangGraph.

A separação entre interpretação das solicitações, regras de negócio, comunicação com serviços externos e orquestração contribui para uma arquitetura organizada, compreensível e verificável.

A implementação determinística das regras de classificação permite que os cálculos permaneçam sob controle do código Python, enquanto o LLM atua na interpretação das solicitações e na comunicação dos resultados.

Os resultados obtidos nos testes demonstram o funcionamento da solução nos cenários avaliados, respeitando as restrições e os objetivos definidos para o projeto.