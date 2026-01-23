"""Rotas para o endpoint de chat."""
import azure.functions as func
import logging
import json
from models.message import UserMessage
from controllers.chat_controller import ChatController


def register_routes(app: func.FunctionApp) -> None:
    """
    Registra as rotas de chat na aplicação Azure Function.
    
    Args:
        app: Instância do FunctionApp
    """
    
    # Instância do controller (singleton para esta função)
    chat_controller = ChatController()
    
    @app.route(route="chat", auth_level=func.AuthLevel.ANONYMOUS, methods=["POST"])
    def chat_endpoint(req: func.HttpRequest) -> func.HttpResponse:
        """
        Endpoint para processar mensagens de chat.
        
        Espera um JSON no formato:
        {
            "message": "mensagem do usuário",
            "user_id": "opcional",
            "session_id": "opcional"
        }
        
        Retorna:
        {
            "success": true/false,
            "response": "resposta do chatbot",
            "error_message": "mensagem de erro (se houver)",
            "session_id": "id da sessão (se fornecido ou gerado)"
        }
        """
        logging.info('Endpoint /chat recebeu uma requisição')
        
        try:
            # Extrair JSON do request
            try:
                req_body = req.get_json()
            except ValueError:
                logging.warning("Request sem JSON válido")
                return func.HttpResponse(
                    json.dumps({
                        "success": False,
                        "response": "",
                        "error_message": "Request deve conter um JSON válido"
                    }),
                    mimetype="application/json",
                    status_code=400
                )
            
            # Criar objeto UserMessage
            try:
                user_message = UserMessage.from_dict(req_body)
            except ValueError as e:
                logging.warning(f"Erro ao criar UserMessage: {str(e)}")
                return func.HttpResponse(
                    json.dumps({
                        "success": False,
                        "response": "",
                        "error_message": str(e)
                    }),
                    mimetype="application/json",
                    status_code=400
                )
            
            # Processar mensagem através do controller
            chat_response = chat_controller.process_chat_message(user_message)
            
            # Determinar status code baseado no sucesso
            status_code = 200 if chat_response.success else 400
            
            # Retornar resposta
            return func.HttpResponse(
                json.dumps(chat_response.to_dict()),
                mimetype="application/json",
                status_code=status_code
            )
            
        except Exception as e:
            # Erro inesperado
            logging.error(f"Erro inesperado no endpoint /chat: {str(e)}", exc_info=True)
            return func.HttpResponse(
                json.dumps({
                    "success": False,
                    "response": "",
                    "error_message": f"Erro interno do servidor: {str(e)}"
                }),
                mimetype="application/json",
                status_code=500
            )
