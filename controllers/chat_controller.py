"""Controller responsável por orquestrar o fluxo de chat."""
import logging
import uuid
from models.message import UserMessage
from models.response import ChatResponse
from services.validation_service import ValidationService, ValidationError
from services.chatbot_service import ChatbotService


class ChatController:
    """Controller que orquestra a validação e processamento de mensagens."""
    
    def __init__(self):
        """Inicializa o controller com os services necessários."""
        self.logger = logging.getLogger(__name__)
        self.validation_service = ValidationService()
        self.chatbot_service = ChatbotService()
    
    def process_chat_message(self, user_message: UserMessage) -> ChatResponse:
        """
        Processa uma mensagem do usuário.
        
        Fluxo:
        1. Valida a mensagem
        2. Valida o session_id
        3. Envia para o chatbot
        4. Retorna a resposta formatada
        
        Args:
            user_message: Mensagem do usuário
            
        Returns:
            Resposta do chatbot ou erro
        """
        try:
            # 1. Validar mensagem
            self.logger.info("Validando mensagem do usuário")
            self.validation_service.validate_message(user_message.message)
            
            # 2. Garantir session_id (gera se não veio)
            if not user_message.session_id:
                user_message.session_id = str(uuid.uuid4())
                self.logger.info(f"Session ID gerado: {user_message.session_id}")
            else:
                self.logger.info("Validando session_id")
                self.validation_service.validate_session_id(user_message.session_id)
            
            # 3. Processar com o chatbot
            self.logger.info("Enviando mensagem para o chatbot")
            bot_response = self.chatbot_service.process_message(
                message=user_message.message,
                session_id=user_message.session_id
            )
            
            # 4. Adicionar ao histórico
            self.chatbot_service.add_to_history(
                session_id=user_message.session_id,
                role="user",
                content=user_message.message
            )
            self.chatbot_service.add_to_history(
                session_id=user_message.session_id,
                role="assistant",
                content=bot_response
            )
            
            # 5. Retornar resposta de sucesso
            self.logger.info("Mensagem processada com sucesso")
            return ChatResponse(
                response=bot_response,
                success=True,
                session_id=user_message.session_id
            )
            
        except ValidationError as e:
            # Erro de validação
            self.logger.warning(f"Erro de validação: {str(e)}")
            return ChatResponse.error(f"Erro de validação: {str(e)}")
            
        except Exception as e:
            # Erro inesperado
            self.logger.error(f"Erro ao processar mensagem: {str(e)}", exc_info=True)
            return ChatResponse.error(f"Erro ao processar mensagem: {str(e)}")
