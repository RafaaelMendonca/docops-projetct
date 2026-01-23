# Checklist - Projeto Chatbot Azure Function

## Status Geral: PROJETO FUNCIONAL

## Arquitetura Implementada

### Estrutura MVC
- [x] Models
  - [x] UserMessage (message, session_id opcional)
  - [x] ChatResponse (response, success, error_message, session_id)
- [x] Services
  - [x] ValidationService (validacoes de mensagem e session_id)
  - [x] ChatbotService (Groq + contexto)
  - [x] SearchService (Azure AI Search semantico)
- [x] Controllers
  - [x] ChatController (orquestracao do fluxo)
- [x] Routes
  - [x] chat_routes.py (POST /chat)
- [x] Config
  - [x] settings.py

## Validacoes

### Mensagens
- [x] Nao pode ser None
- [x] Nao pode estar vazia (trim)
- [x] Tamanho minimo: 1
- [x] Tamanho maximo: 4000

### Session ID
- [x] Se informado, deve ser valido (3 a 100 chars)
- [x] Se nao informado na primeira mensagem, backend gera UUID

## Chatbot - Groq

- [x] Modelo: llama-3.3-70b-versatile
- [x] API Groq (OpenAI compatible)
- [x] Timeout 30s
- [x] Historico por session_id em memoria
- [x] Tratamento de erros HTTP/timeout/conexao

## Azure AI Search

- [x] Busca semantica (semantic configuration)
- [x] Campo de conteudo: chunk
- [x] Contexto injetado no prompt do chatbot
- [x] Variaveis de ambiente configuradas

## Endpoint /chat

### Request
- [x] Aceita JSON com `message`
- [x] `session_id` opcional na primeira mensagem

### Response
- [x] Retorna `session_id` gerado quando ausente
- [x] Retorna erro de validacao quando necessario

## Configuracao do Ambiente

### local.settings.json
- [x] GROQ_API_KEY
- [x] CHATBOT_MODEL
- [x] CHATBOT_TEMPERATURE
- [x] CHATBOT_MAX_TOKENS
- [x] CHATBOT_TOP_P
- [x] AZURE_SEARCH_ENDPOINT
- [x] AZURE_SEARCH_KEY
- [x] AZURE_SEARCH_INDEX
- [x] AZURE_SEARCH_SEMANTIC_CONFIG
- [x] AZURE_SEARCH_TOP_K

### Dependencias
- [x] azure-functions
- [x] requests
- [x] azure-search-documents
- [x] azure-core

## Testes Recomendados

- [ ] Primeira mensagem sem session_id (gera UUID)
- [ ] Mensagem com session_id valido
- [ ] Mensagem vazia (erro de validacao)
- [ ] Mensagem muito longa (erro de validacao)
- [ ] Azure AI Search retornando contexto

## Observacoes

- Historico em memoria nao e persistente e nao e compartilhado entre instancias.
- Para isolamento real e duravel, usar storage externo (Redis/Cosmos).
