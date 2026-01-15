"""Service de validação de mensagens."""
import logging
from config.settings import Settings


class ValidationError(Exception):
    """Exceção customizada para erros de validação."""
    pass


class ValidationService:
    """Service responsável por validar mensagens do usuário."""
    
    def __init__(self):
        """Inicializa o service de validação."""
        self.logger = logging.getLogger(__name__)
        self.min_length = Settings.MIN_MESSAGE_LENGTH
        self.max_length = Settings.MAX_MESSAGE_LENGTH
    
    def validate_message(self, message: str) -> None:
        """
        Valida uma mensagem do usuário.
        
        Args:
            message: Mensagem a ser validada
            
        Raises:
            ValidationError: Se a mensagem não passar nas validações
        """
        # Verifica se a mensagem não é None
        if message is None:
            self.logger.warning("Tentativa de validar mensagem None")
            raise ValidationError("Mensagem não pode ser nula")
        
        # Remove espaços em branco
        message_stripped = message.strip()
        
        # Valida se não está vazia
        if not message_stripped:
            self.logger.warning("Tentativa de enviar mensagem vazia")
            raise ValidationError("Mensagem não pode estar vazia")
        
        # Valida tamanho mínimo
        if len(message_stripped) < self.min_length:
            self.logger.warning(f"Mensagem muito curta: {len(message_stripped)} caracteres")
            raise ValidationError(
                f"Mensagem deve ter pelo menos {self.min_length} caractere(s)"
            )
        
        # Valida tamanho máximo
        if len(message_stripped) > self.max_length:
            self.logger.warning(f"Mensagem muito longa: {len(message_stripped)} caracteres")
            raise ValidationError(
                f"Mensagem não pode exceder {self.max_length} caracteres. "
                f"Tamanho atual: {len(message_stripped)}"
            )
        
        self.logger.info(f"Mensagem validada com sucesso: {len(message_stripped)} caracteres")
    
    def validate_session_id(self, session_id: str) -> None:
        """
        Valida um session_id.
        
        Args:
            session_id: ID da sessão a ser validado
            
        Raises:
            ValidationError: Se o session_id não passar nas validações
        """
        # Verifica se o session_id não é None
        if session_id is None:
            self.logger.warning("Tentativa de validar session_id None")
            raise ValidationError("Session ID não pode ser nulo")
        
        # Remove espaços em branco
        session_id_stripped = session_id.strip()
        
        # Valida se não está vazio
        if not session_id_stripped:
            self.logger.warning("Tentativa de usar session_id vazio")
            raise ValidationError("Session ID não pode estar vazio")
        
        # Valida tamanho mínimo (pelo menos 3 caracteres)
        if len(session_id_stripped) < 3:
            self.logger.warning(f"Session ID muito curto: {len(session_id_stripped)} caracteres")
            raise ValidationError("Session ID deve ter pelo menos 3 caracteres")
        
        # Valida tamanho máximo (máximo 100 caracteres)
        if len(session_id_stripped) > 100:
            self.logger.warning(f"Session ID muito longo: {len(session_id_stripped)} caracteres")
            raise ValidationError(
                f"Session ID não pode exceder 100 caracteres. "
                f"Tamanho atual: {len(session_id_stripped)}"
            )
        
        self.logger.info(f"Session ID validado com sucesso: {session_id_stripped}")
    
    def is_valid_message(self, message: str) -> bool:
        """
        Verifica se uma mensagem é válida sem lançar exceção.
        
        Args:
            message: Mensagem a ser validada
            
        Returns:
            True se a mensagem é válida, False caso contrário
        """
        try:
            self.validate_message(message)
            return True
        except ValidationError:
            return False

