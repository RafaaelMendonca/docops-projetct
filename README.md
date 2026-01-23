# Azure Function - Chatbot com Arquitetura MVC

Aplicacao Azure Function estruturada em camadas (MVC) para processamento de mensagens de chat com integracao Groq e enriquecimento com Azure AI Search (busca semantica).

## Estrutura do Projeto

```
docops-project/
+-- function_app.py          # Core da aplicacao
+-- config/                  # Configuracoes
¦   +-- __init__.py
¦   +-- settings.py          # Configuracoes centralizadas
+-- models/                  # Modelos de dados
¦   +-- __init__.py
¦   +-- message.py           # Model de mensagem do usuario
¦   +-- response.py          # Model de resposta do chatbot
+-- services/                # Logica de negocio
¦   +-- __init__.py
¦   +-- validation_service.py  # Validacoes de mensagens
¦   +-- chatbot_service.py     # Integracao com Groq + contexto
¦   +-- search_service.py      # Azure AI Search (semantico)
+-- controllers/             # Orquestracao
¦   +-- __init__.py
¦   +-- chat_controller.py  # Controller de chat
+-- routes/                  # Rotas HTTP
    +-- __init__.py
    +-- chat_routes.py      # Endpoint /chat
```

## Endpoint Disponivel

### POST `/chat`

Processa mensagens de chat atraves do chatbot.

Request (primeira mensagem pode vir sem session_id):
```json
{
  "message": "Ola, como voce esta?"
}
```

Request (mensagens seguintes com session_id):
```json
{
  "message": "Continuar a conversa",
  "session_id": "session-uuid"
}
```

Response (Sucesso):
```json
{
  "success": true,
  "response": "Resposta do chatbot",
  "session_id": "session-uuid"
}
```

Response (Erro de Validacao):
```json
{
  "success": false,
  "response": "",
  "error_message": "Mensagem nao pode exceder 4000 caracteres. Tamanho atual: 5000"
}
```

## Configuracoes

As configuracoes estao centralizadas em `config/settings.py`.

### Chatbot (Groq)
- `CHATBOT_MODEL`
- `CHATBOT_TEMPERATURE`
- `CHATBOT_MAX_TOKENS`
- `CHATBOT_TOP_P`
- `GROQ_API_KEY`
- `CHATBOT_API_URL`

### Azure AI Search (semantico)
- `AZURE_SEARCH_ENDPOINT`
- `AZURE_SEARCH_KEY`
- `AZURE_SEARCH_INDEX`
- `AZURE_SEARCH_SEMANTIC_CONFIG` (default: rag-1768959995543-semantic-configuration)
- `AZURE_SEARCH_TOP_K`

### Variaveis de Ambiente

Configure no arquivo `local.settings.json` (local) ou App Settings (Azure):

```json
{
  "IsEncrypted": false,
  "Values": {
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "AzureWebJobsStorage": "UseDevelopmentStorage=true",
    "GROQ_API_KEY": "sua-chave-groq-aqui",
    "CHATBOT_MODEL": "llama-3.3-70b-versatile",
    "CHATBOT_TEMPERATURE": "0.7",
    "CHATBOT_MAX_TOKENS": "1024",
    "CHATBOT_TOP_P": "1.0",
    "AZURE_SEARCH_ENDPOINT": "https://<seu-servico>.search.windows.net",
    "AZURE_SEARCH_KEY": "sua-chave-search-aqui",
    "AZURE_SEARCH_INDEX": "seu-indice",
    "AZURE_SEARCH_SEMANTIC_CONFIG": "nome-da-config",
    "AZURE_SEARCH_TOP_K": "5",
    "languageWorkers__python__defaultExecutablePath": "C:\\Users\\SEU_USUARIO\\caminho\\para\\.venv\\Scripts\\python.exe"
  }
}
```

## Validacoes Implementadas

### Mensagens
- Nao podem ser vazias
- Tamanho minimo: 1
- Tamanho maximo: 4000

### Session ID
- Se informado, deve ter 3 a 100 caracteres
- Se nao informado na primeira mensagem, o backend gera um UUID

## Integracao com Azure AI Search

- Busca semantica no campo `chunk`
- Retorna `chunk`, `title`, `parent_id`, `chunk_id`
- Contexto e injetado no prompt do chatbot

## Exemplos de Uso

### Primeira mensagem (sem session_id)
```bash
curl.exe -X POST http://localhost:7071/api/chat -H "Content-Type: application/json" -d "{\"message\": \"Ola!\"}"
```

### Mensagem com session_id
```bash
curl.exe -X POST http://localhost:7071/api/chat -H "Content-Type: application/json" -d "{\"message\": \"Continuar\", \"session_id\": \"session-uuid\"}"
```

## Executando Localmente

1. Instalar dependencias:
```bash
pip install -r requirements.txt
```

2. Configurar variaveis de ambiente em `local.settings.json`

3. Executar a funcao:
```bash
func start
```

## Melhorias Futuras

1. Persistencia de historico (Redis/Cosmos)
2. Autenticacao e autorizacao
3. Rate limiting

## Arquitetura

```
Request -> chat_routes.py -> ChatController -> ValidationService
                                      |-> SearchService (Azure AI Search)
                                      |-> ChatbotService (Groq)
```
