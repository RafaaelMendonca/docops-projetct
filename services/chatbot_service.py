"""Service do chatbot - Esqueleto para integraÃ§Ã£o com modelos Llama."""
import logging
import requests
from typing import Dict, List, Optional

from config.settings import Settings
from services.search_service import SearchService


class ChatbotService:
    """
    Service responsÃ¡vel por processar mensagens atravÃ©s do chatbot.

    Este Ã© um esqueleto preparado para integraÃ§Ã£o com modelos Llama
    (Groq, Ollama, ou outros provedores de API compatÃ­veis).
    """

    def __init__(self):
        """Inicializa o service do chatbot."""
        self.logger = logging.getLogger(__name__)
        self.model = Settings.CHATBOT_MODEL
        self.temperature = Settings.CHATBOT_TEMPERATURE
        self.max_tokens = Settings.CHATBOT_MAX_TOKENS
        self.top_p = Settings.CHATBOT_TOP_P
        self.api_key = Settings.CHATBOT_API_KEY
        self.api_url = Settings.CHATBOT_API_URL

        # HistÃ³rico de conversaÃ§Ã£o (pode ser implementado com banco de dados)
        self.conversation_history: Dict[str, List[Dict]] = {}

        # Azure AI Search (opcional)
        self.search_service: Optional[SearchService] = None
        try:
            self.search_service = SearchService()
        except Exception as e:
            self.logger.warning(f"Azure AI Search desativado: {str(e)}")

    def process_message(self, message: str, session_id: str) -> str:
        """
        Processa uma mensagem do usuÃ¡rio e retorna a resposta do chatbot.

        Args:
            message: Mensagem do usuÃ¡rio
            session_id: ID da sessÃ£o para manter contexto

        Returns:
            Resposta do chatbot

        Note:
            Este Ã© um mÃ©todo placeholder. Implemente a lÃ³gica de chamada
            Ã  API do modelo Llama escolhido (Groq, Ollama, etc.)
        """
        self.logger.info(f"Processando mensagem para sessÃ£o: {session_id}")

        # 1. Preparar mensagens no formato esperado (com contexto, se houver)
        context = self._build_context(message)
        messages = self._prepare_messages(message, session_id, context)

        # 2. Fazer chamada Ã  API (implementar quando escolher o modelo)
        response = self._call_llama_api(messages)

        # 3. Extrair e retornar resposta
        return response

    def _prepare_messages(self, message: str, session_id: str, context: str) -> List[Dict]:
        """
        Prepara as mensagens no formato esperado pelos modelos Llama.

        Args:
            message: Mensagem atual do usuÃ¡rio
            session_id: ID da sessÃ£o

        Returns:
            Lista de mensagens formatadas
        """
        # Formato padrÃ£o para modelos Llama (compatÃ­vel com OpenAI Chat API)
        system_prompt = "VocÃª Ã© um assistente Ãºtil e prestativo."
        if context:
            system_prompt += (
                "\nUse o contexto abaixo para responder. "
                "Se a resposta nÃ£o estiver no contexto, diga que nÃ£o encontrou."
                f"\n\nContexto:\n{context}"
            )

        messages = [{"role": "system", "content": system_prompt}]

        # Adicionar histÃ³rico se existir
        if session_id in self.conversation_history:
            messages.extend(self.conversation_history[session_id])

        # Adicionar mensagem atual
        messages.append({"role": "user", "content": message})

        return messages

    def _build_context(self, query: str) -> str:
        """Busca contexto no Azure AI Search e monta um bloco de texto."""
        if not self.search_service:
            return ""

        try:
            results = self.search_service.semantic_search(query)
        except Exception as e:
            self.logger.warning(f"Falha ao consultar Azure AI Search: {str(e)}")
            return ""

        if not results:
            return ""

        parts: List[str] = []
        for idx, item in enumerate(results, start=1):
            title = item.get("title") or "Sem tÃ­tulo"
            chunk = item.get("chunk") or ""
            parts.append(f"[{idx}] {title}\n{chunk}")

        return "\n\n".join(parts)

    def _call_llama_api(self, messages: List[Dict]) -> str:
        """
        Faz a chamada Ã  API do modelo Llama via Groq.

        Args:
            messages: Lista de mensagens formatadas

        Returns:
            Resposta do modelo

        Raises:
            Exception: Se houver erro na chamada Ã  API
        """
        self.logger.info(f"Chamando API Groq com modelo: {self.model}")

        # Verificar se a API key estÃ¡ configurada
        if not self.api_key:
            error_msg = "GROQ_API_KEY nÃ£o configurada. Configure a chave no arquivo .env"
            self.logger.error(error_msg)
            raise ValueError(error_msg)

        # Preparar headers
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

        # Preparar payload
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "top_p": self.top_p,
        }

        try:
            # Fazer chamada Ã  API
            self.logger.debug(f"Enviando request para: {self.api_url}")
            response = requests.post(self.api_url, json=payload, headers=headers, timeout=30)

            # Verificar status code
            response.raise_for_status()

            # Extrair resposta
            response_data = response.json()
            bot_message = response_data["choices"][0]["message"]["content"]

            self.logger.info("Resposta recebida com sucesso da API Groq")
            return bot_message

        except requests.exceptions.Timeout:
            error_msg = "Timeout ao chamar API Groq. Tente novamente."
            self.logger.error(error_msg)
            raise Exception(error_msg)

        except requests.exceptions.HTTPError as e:
            error_msg = f"Erro HTTP ao chamar API Groq: {e.response.status_code} - {e.response.text}"
            self.logger.error(error_msg)
            raise Exception(error_msg)

        except requests.exceptions.RequestException as e:
            error_msg = f"Erro de conexÃ£o ao chamar API Groq: {str(e)}"
            self.logger.error(error_msg)
            raise Exception(error_msg)

        except (KeyError, IndexError) as e:
            error_msg = f"Erro ao processar resposta da API Groq: {str(e)}"
            self.logger.error(error_msg)
            raise Exception(error_msg)

    def add_to_history(self, session_id: str, role: str, content: str) -> None:
        """
        Adiciona uma mensagem ao histÃ³rico da conversaÃ§Ã£o.

        Args:
            session_id: ID da sessÃ£o
            role: Papel (user, assistant, system)
            content: ConteÃºdo da mensagem
        """
        if session_id not in self.conversation_history:
            self.conversation_history[session_id] = []

        self.conversation_history[session_id].append({"role": role, "content": content})

    def clear_history(self, session_id: str) -> None:
        """
        Limpa o histÃ³rico de uma sessÃ£o.

        Args:
            session_id: ID da sessÃ£o
        """
        if session_id in self.conversation_history:
            del self.conversation_history[session_id]
            self.logger.info(f"HistÃ³rico limpo para sessÃ£o: {session_id}")
