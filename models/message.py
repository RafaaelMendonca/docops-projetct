"""Model para mensagens do usuário."""
from typing import Optional
from dataclasses import dataclass


@dataclass
class UserMessage:
    """Representa uma mensagem do usuário."""
    
    message: str
    session_id: str
    
    @classmethod
    def from_dict(cls, data: dict) -> 'UserMessage':
        """
        Cria uma instância de UserMessage a partir de um dicionário.
        
        Args:
            data: Dicionário com os dados da mensagem
            
        Returns:
            Instância de UserMessage
            
        Raises:
            ValueError: Se os campos obrigatórios não estiverem presentes
        """
        if 'message' not in data:
            raise ValueError("Campo 'message' é obrigatório")
        
        if 'session_id' not in data:
            raise ValueError("Campo 'session_id' é obrigatório")
        
        return cls(
            message=data['message'],
            session_id=data['session_id']
        )
    
    def to_dict(self) -> dict:
        """
        Converte a mensagem para dicionário.
        
        Returns:
            Dicionário com os dados da mensagem
        """
        return {
            'message': self.message,
            'session_id': self.session_id
        }
