import sys
import os

# Безопасная настройка кодировки (защита от None в .exe)
if sys.stdout is not None:
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
else:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")

from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

class AIServiceError(Exception):
    pass

def ask_ai(messages):
    # Ключ из личного кабинета сбер
    GIGACHAT_CREDENTIALS = "MDFhMjI3MmQtYjhhNS03OGNhLWFmNWItNTNkYTAxMjMyNWRkOjg0MGU3NDUyLWIzZTktNDlkOS1iODJiLWVlNGIyZDJmYzU1ZA=="
    
    try:
        # Создаем список сообщений, принудительно кодируя текст в UTF-8
        gigachat_messages = []
        
        # Системная инструкция
        gigachat_messages.append(Messages(
            role=MessagesRole.SYSTEM,
            content="Ты — умный ИИ-ассистент в банковской CRM. Отвечай кратко, по делу.".encode('utf-8').decode('utf-8')
        ))
        
        # История диалога
        for msg in messages:
            role = MessagesRole.USER if msg['role'] == 'user' else MessagesRole.ASSISTANT
            content = msg['content'].encode('utf-8').decode('utf-8')
            gigachat_messages.append(Messages(role=role, content=content))

        with GigaChat(
            credentials=GIGACHAT_CREDENTIALS,
            verify_ssl_certs=False,
            scope="GIGACHAT_API_PERS",
            model="GigaChat-2"
        ) as client:
            chat = Chat(messages=gigachat_messages)
            response = client.chat(chat)
            return response.choices[0].message.content
            
    except Exception as e:
        raise AIServiceError(f"Ошибка GigaChat: {e}")