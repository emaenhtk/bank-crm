from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

class AIServiceError(Exception):
    pass

def ask_ai(messages):
    GIGACHAT_CREDENTIALS = "MDFhMjI3MmQtYjhhNS03OGNhLWFmNWItNTNkYTAxMjMyNWRkOjg0MGU3NDUyLWIzZTktNDlkOS1iODJiLWVlNGIyZDJmYzU1ZA=="  # <--- вставить ключ
    
    try:
        # Кодируем сообщения в UTF-8, чтобы библиотека не ругалась
        encoded_messages = []
        for msg in messages:
            content = msg['content'].encode('utf-8').decode('utf-8')
            role = MessagesRole.USER if msg['role'] == 'user' else MessagesRole.ASSISTANT
            encoded_messages.append(Messages(role=role, content=content))
        
        encoded_messages.insert(0, Messages(
            role=MessagesRole.SYSTEM,
            content="Ты — умный ИИ-ассистент в банковской CRM. Отвечай кратко, по делу."
        ))

        with GigaChat(
            credentials=GIGACHAT_CREDENTIALS,
            verify_ssl_certs=False,
            scope="GIGACHAT_API_PERS"
        ) as client:
            chat = Chat(messages=encoded_messages)
            response = client.chat(chat)
            return response.messages[0].content
            
    except Exception as e:
        raise AIServiceError(f"Ошибка GigaChat: {e}")