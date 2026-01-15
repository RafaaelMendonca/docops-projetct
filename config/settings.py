"""Configurações centralizadas da aplicação."""
import os


class Settings:
    """Classe de configurações da aplicação."""
    
    # Validação de mensagens
    MIN_MESSAGE_LENGTH = 1
    MAX_MESSAGE_LENGTH = 4000  # Limite padrão para modelos Llama
    
    # Configurações do Chatbot
    CHATBOT_MODEL = os.getenv("CHATBOT_MODEL", "llama-3.3-70b-versatile")  # Modelo Groq
    CHATBOT_TEMPERATURE = float(os.getenv("CHATBOT_TEMPERATURE", "0.7"))
    CHATBOT_MAX_TOKENS = int(os.getenv("CHATBOT_MAX_TOKENS", "1024"))
    CHATBOT_TOP_P = float(os.getenv("CHATBOT_TOP_P", "1.0"))
    
    # API Keys (configurar via local.settings.json ou variáveis de ambiente)
    CHATBOT_API_KEY = os.getenv("GROQ_API_KEY", "")  # Carrega GROQ_API_KEY
    CHATBOT_API_URL = os.getenv("CHATBOT_API_URL", "https://api.groq.com/openai/v1/chat/completions")
    
    # Configurações de logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
