"""Service do chatbot - Esqueleto para integração com modelos Llama."""
import logging
import requests
from typing import Dict, List, Optional

from config.settings import Settings
from services.search_service import SearchService


class ChatbotService:
    """
    Service responsável por processar mensagens através do chatbot.

    Este é um esqueleto preparado para integração com modelos Llama
    (Groq, Ollama, ou outros provedores de API compatíveis).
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

        # Histórico de conversação (pode ser implementado com banco de dados)
        self.conversation_history: Dict[str, List[Dict]] = {}

        # Azure AI Search (opcional)
        self.search_service: Optional[SearchService] = None
        try:
            self.search_service = SearchService()
        except Exception as e:
            self.logger.warning(f"Azure AI Search desativado: {str(e)}")

    def process_message(self, message: str, session_id: str) -> str:
        """
        Processa uma mensagem do usuário e retorna a resposta do chatbot.

        Args:
            message: Mensagem do usuário
            session_id: ID da sessão para manter contexto

        Returns:
            Resposta do chatbot

        Note:
            Este é um método placeholder. Implemente a lógica de chamada
            à API do modelo Llama escolhido (Groq, Ollama, etc.)
        """
        self.logger.info(f"Processando mensagem para sessão: {session_id}")

        # 1. Preparar mensagens no formato esperado (com contexto, se houver)
        context = self._build_context(message)
        messages = self._prepare_messages(message, session_id, context)

        # 2. Fazer chamada à API (implementar quando escolher o modelo)
        response = self._call_llama_api(messages)

        # 3. Extrair e retornar resposta
        return response

    def _prepare_messages(self, message: str, session_id: str, context: str) -> List[Dict]:
        """
        Prepara as mensagens no formato esperado pelos modelos Llama.

        Args:
            message: Mensagem atual do usuário
            session_id: ID da sessão

        Returns:
            Lista de mensagens formatadas
        """
        # Formato padrão para modelos Llama (compatível com OpenAI Chat API)
        system_prompt = "Você é um assistente útil e prestativo."
        if context:
            system_prompt += (
                "\nUse o contexto abaixo para responder. "
                "Se a resposta não estiver no contexto, diga que não encontrou."
                f"\n\nContexto:\n{context}"
            )

        messages = [{"role": "system", "content": system_prompt}]

        # Adicionar histórico se existir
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
            title = item.get("title") or "Sem título"
            chunk = item.get("chunk") or ""
            parts.append(f"[{idx}] {title}\n{chunk}")

        return "\n\n".join(parts)

    def _call_llama_api(self, messages: List[Dict]) -> str:
        """
        Faz a chamada à API do modelo Llama via Groq.

        Args:
            messages: Lista de mensagens formatadas

        Returns:
            Resposta do modelo

        Raises:
            Exception: Se houver erro na chamada à API
        """
        self.logger.info(f"Chamando API Groq com modelo: {self.model}")

        # Verificar se a API key está configurada
        if not self.api_key:
            error_msg = "GROQ_API_KEY não configurada. Configure a chave no arquivo .env"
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
            # Fazer chamada à API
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
            error_msg = f"Erro de conexão ao chamar API Groq: {str(e)}"
            self.logger.error(error_msg)
            raise Exception(error_msg)

        except (KeyError, IndexError) as e:
            error_msg = f"Erro ao processar resposta da API Groq: {str(e)}"
            self.logger.error(error_msg)
            raise Exception(error_msg)

    def add_to_history(self, session_id: str, role: str, content: str) -> None:
        """
        Adiciona uma mensagem ao histórico da conversação.

        Args:
            session_id: ID da sessão
            role: Papel (user, assistant, system)
            content: Conteúdo da mensagem
        """
        if session_id not in self.conversation_history:
            self.conversation_history[session_id] = []

        self.conversation_history[session_id].append({"role": role, "content": content})

    def clear_history(self, session_id: str) -> None:
        """
        Limpa o histórico de uma sessão.

        Args:
            session_id: ID da sessão
        """
        if session_id in self.conversation_history:
            del self.conversation_history[session_id]
            self.logger.info(f"Histórico limpo para sessão: {session_id}")
