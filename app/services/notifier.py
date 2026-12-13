import threading
import time

def send_notification_background(message):
    """Эта функция имитирует отправку Email/уведомления с задержкой"""
    def worker():
        time.sleep(2)  # Имитируем задержку
        print(f"\n[ФОНОВОЕ УВЕДОМЛЕНИЕ]: {message}\n")
        

    # Запускаем в отдельном потоке
    thread = threading.Thread(target=worker)
    thread.start()