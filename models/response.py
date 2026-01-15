"""Model para respostas do chatbot."""
from typing import Optional
from dataclasses import dataclass


@dataclass
class ChatResponse:
    """Representa uma resposta do chatbot."""
    
    response: str
    success: bool = True
    error_message: Optional[str] = None
    session_id: Optional[str] = None
    
    def to_dict(self) -> dict:
        """
        Converte a resposta para dicionário.
        
        Returns:
            Dicionário com os dados da resposta
        """
        result = {
            'success': self.success,
            'response': self.response
        }
        
        if self.error_message:
            result['error_message'] = self.error_message
            
        if self.session_id:
            result['session_id'] = self.session_id
            
        return result
    
    @classmethod
    def error(cls, error_message: str) -> 'ChatResponse':
        """
        Cria uma resposta de erro.
        
        Args:
            error_message: Mensagem de erro
            
        Returns:
            Instância de ChatResponse com erro
        """
        return cls(
            response="",
            success=False,
            error_message=error_message
        )
