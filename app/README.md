# Bank CRM

## Описание
CRM-система для управления задачами с Канбан-доской и ИИ-ассистентом.

## Установка и запуск (из исходников)
1. Клонируйте репозиторий.
2. Создайте виртуальное окружение: `python -m venv venv`
3. Активируйте: `venv\Scripts\activate`
4. Установите зависимости: `pip install -r requirements.txt`
5. Запустите: `python run.py`

## Сборка в .exe
1. Установите PyInstaller: `pip install pyinstaller`
2. Выполните: `pyinstaller --onefile --windowed --add-data "app/templates;app/templates" --add-data "app/static;app/static" run.py`
3. Готовый файл: `dist/run.exe`

## Архитектура
- `app/` — основной код (routes, models, services, repositories)
- `app/static/` — CSS, JS, загрузки
- `app/templates/` — HTML-шаблоны (Jinja2)
- `bank_crm.db` — база данных SQLite