"""
Azure Function App - Core da Aplicação

Este arquivo é o ponto de entrada da aplicação Azure Function.
Todas as rotas são registradas através do módulo routes.
"""
import azure.functions as func
import logging
from routes import register_routes

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Criação da instância da App (Core)
app = func.FunctionApp()

# Registrar todas as rotas da aplicação
register_routes(app)

logging.info("Azure Function App inicializada com sucesso")