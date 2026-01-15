# Azure Function - Chatbot com Arquitetura MVC

Aplicação Azure Function estruturada em camadas (MVC) para processamento de mensagens de chat com integração para modelos Llama.

## 📁 Estrutura do Projeto

```
docops-project/
├── function_app.py          # Core da aplicação
├── config/                  # Configurações
│   ├── __init__.py
│   └── settings.py         # Configurações centralizadas
├── models/                  # Modelos de dados
│   ├── __init__.py
│   ├── message.py          # Model de mensagem do usuário
│   └── response.py         # Model de resposta do chatbot
├── services/                # Lógica de negócio
│   ├── __init__.py
│   ├── validation_service.py  # Validações de mensagens
│   └── chatbot_service.py     # Integração com chatbot Llama
├── controllers/             # Orquestração
│   ├── __init__.py
│   └── chat_controller.py  # Controller de chat
└── routes/                  # Rotas HTTP
    ├── __init__.py
    └── chat_routes.py      # Endpoint /chat
```

## 🚀 Endpoint Disponível

### POST `/chat`

Processa mensagens de chat através do chatbot.

**Request:**
```json
{
    "message": "Olá, como você está?",
    "session_id": "session456"
}
```

**Response (Sucesso):**
```json
{
    "success": true,
    "response": "Olá! Estou bem, obrigado por perguntar. Como posso ajudá-lo?",
    "session_id": "session456"
}
```

**Response (Erro de Validação):**
```json
{
    "success": false,
    "response": "",
    "error_message": "Mensagem não pode exceder 4000 caracteres. Tamanho atual: 5000"
}
```

## ⚙️ Configurações

As configurações estão centralizadas em `config/settings.py`:

### Validação de Mensagens
- `MIN_MESSAGE_LENGTH`: Tamanho mínimo (padrão: 1)
- `MAX_MESSAGE_LENGTH`: Tamanho máximo (padrão: 4000)

### Chatbot (Modelos Llama)
- `CHATBOT_MODEL`: Modelo a ser usado (padrão: "llama-3.3-70b-versatile")
- `CHATBOT_TEMPERATURE`: Temperatura (padrão: 0.7)
- `CHATBOT_MAX_TOKENS`: Máximo de tokens (padrão: 1024)
- `CHATBOT_TOP_P`: Top P (padrão: 1.0)
- `GROQ_API_KEY`: Chave da API Groq (obrigatório - configurar no local.settings.json)
- `CHATBOT_API_URL`: URL da API (padrão: https://api.groq.com/openai/v1/chat/completions)

### Variáveis de Ambiente

Configure no arquivo `local.settings.json`:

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
    "languageWorkers__python__defaultExecutablePath": "C:\\Users\\SEU_USUARIO\\caminho\\para\\.venv\\Scripts\\python.exe"
  }
}
```

## 🔧 Validações Implementadas

O `ValidationService` implementa as seguintes validações:

### Validações de Mensagem
1. ✅ **Mensagem não nula**: Verifica se a mensagem não é `None`
2. ✅ **Mensagem não vazia**: Verifica se a mensagem (após trim) não está vazia
3. ✅ **Tamanho mínimo**: Verifica se atende ao tamanho mínimo configurado (1 caractere)
4. ✅ **Tamanho máximo**: Verifica se não excede o tamanho máximo configurado (4000 caracteres)

### Validações de Session ID
1. ✅ **Session ID não nulo**: Verifica se o session_id não é `None`
2. ✅ **Session ID não vazio**: Verifica se o session_id (após trim) não está vazio
3. ✅ **Tamanho mínimo**: Verifica se tem pelo menos 3 caracteres
4. ✅ **Tamanho máximo**: Verifica se não excede 100 caracteres

## 🤖 Integração com Chatbot Llama

✅ **Chatbot totalmente implementado e funcional!**

O `ChatbotService` está integrado com a API Groq usando o modelo **llama-3.3-70b-versatile**.

### Funcionalidades Implementadas

- ✅ Chamadas à API Groq com autenticação
- ✅ Gerenciamento de histórico de conversação por session_id
- ✅ Tratamento completo de erros (timeout, HTTP errors, connection errors)
- ✅ Configuração via variáveis de ambiente
- ✅ Timeout de 30 segundos por request

### Exemplo de Uso Interno

O chatbot é chamado automaticamente pelo `ChatController` quando uma mensagem é enviada para o endpoint `/chat`.

### Formato de Mensagens

O chatbot usa o formato padrão de mensagens compatível com a API OpenAI:

```python
[
    {
        "role": "system",
        "content": "Você é um assistente útil e prestativo."
    },
    {
        "role": "user",
        "content": "Mensagem do usuário"
    }
]
```

## 📝 Exemplos de Uso

### Exemplo 1: Mensagem Simples
```bash
curl -X POST http://localhost:7071/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Olá!"}'
```

### Exemplo 2: Mensagem Completa (Session ID Obrigatório)
```bash
curl -X POST http://localhost:7071/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Qual é a capital do Brasil?",
    "session_id": "abc123"
  }'
```

### Exemplo 3: Mensagem Vazia (Erro)
```bash
curl -X POST http://localhost:7071/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": ""}'
```

Resposta:
```json
{
    "success": false,
    "response": "",
    "error_message": "Erro de validação: Mensagem não pode estar vazia"
}
```

### Exemplo 4: Mensagem Muito Longa (Erro)
```bash
curl -X POST http://localhost:7071/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "mensagem com mais de 4000 caracteres..."}'
```

### Exemplo 5: Session ID Vazio (Erro)
```bash
curl -X POST http://localhost:7071/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Olá!",
    "session_id": ""
  }'
```

Resposta:
```json
{
    "success": false,
    "response": "",
    "error_message": "Erro de validação: Session ID não pode estar vazio"
}
```

### Exemplo 6: Session ID Muito Curto (Erro)
```bash
curl -X POST http://localhost:7071/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Olá!",
    "session_id": "ab"
  }'
```

Resposta:
```json
{
    "success": false,
    "response": "",
    "error_message": "Erro de validação: Session ID deve ter pelo menos 3 caracteres"
}
```

## 🏃 Executando Localmente

1. **Instalar dependências no Python do sistema:**
```bash
pip install -r requirements.txt
```

2. **Configurar variáveis de ambiente** em `local.settings.json`
   - Adicione sua `GROQ_API_KEY`
   - Configure o caminho do Python da venv em `languageWorkers__python__defaultExecutablePath`

3. **Executar a função:**
```bash
func start
```

4. **Testar o endpoint (Windows):**
```bash
curl.exe -X POST http://localhost:7071/api/chat -H "Content-Type: application/json" -d "{\"message\": \"Olá! Como você está?\", \"session_id\": \"session123\"}"
```

Ou use o arquivo de teste:
```bash
curl.exe -X POST http://localhost:7071/api/chat -H "Content-Type: application/json" -d "@test_request.json"
```

## 🎯 Melhorias Futuras

1. **Adicionar persistência:**
   - Implementar banco de dados para histórico de conversas
   - Substituir `conversation_history` em memória por Redis ou MongoDB

2. **Segurança:**
   - Adicionar autenticação e autorização
   - Implementar rate limiting
   - Validação adicional de inputs

3. **Monitoramento:**
   - Adicionar Application Insights
   - Métricas de uso e performance
   - Alertas de erro

## 📚 Arquitetura

### Fluxo de Requisição

```
Request → chat_routes.py → ChatController → ValidationService
                                          ↓
                                    ChatbotService
                                          ↓
                                      Response
```

### Responsabilidades

- **Routes**: Recebe requisições HTTP e retorna respostas
- **Controllers**: Orquestra o fluxo entre services
- **Services**: Implementa lógica de negócio
- **Models**: Define estrutura de dados
- **Config**: Centraliza configurações
