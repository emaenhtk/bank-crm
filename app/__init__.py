import os
import sys
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import jwt
from datetime import datetime, timedelta

# Инициализация расширений (глобально, для доступа из других модулей)
db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    # Определяем, запущено ли приложение как .exe (frozen) или как обычный скрипт
    is_frozen = getattr(sys, 'frozen', False)
    
    if is_frozen:
        # Если это .exe, берем пути к шаблонам и статике из временной папки PyInstaller
        template_folder = os.path.join(sys._MEIPASS, 'app', 'templates')
        static_folder = os.path.join(sys._MEIPASS, 'app', 'static')
        app = Flask(__name__, template_folder=template_folder, static_folder=static_folder)
        # База данных и логи должны лежать РЯДОМ с .exe файлом
        basedir = os.path.dirname(sys.executable) 
    else:
        # При обычном запуске (python run.py) берем корень проекта
        app = Flask(__name__)
        basedir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

    # --- ГЛАВНЫЙ ФИКС ДЛЯ SQLITE ---
    # SQLite не понимает обратные слеши (\) в путях Windows, поэтому заменяем их на прямые (/)
    db_path = os.path.join(basedir, 'bank_crm.db').replace('\\', '/')

    # --- Настройки безопасности и сессий ---
    app.config['SECRET_KEY'] = "dev-secret-key"
    app.config['JWT_SECRET_KEY'] = "super-jwt-secret-key"              
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)         
    
    # Настройки базы данных и загрузки файлов
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join("app", "static", "uploads")

    # --- Настройка логирования ---
    # Создаем обработчик, который пишет в файл app.log (макс 10КБ, 1 бэкап)
    log_path = os.path.join(basedir, 'app.log')
    handler = RotatingFileHandler(log_path, maxBytes=10000, backupCount=1, encoding='utf-8')
    handler.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)

    # Создаем папку для загрузок, если её нет
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # --- Инициализация расширений ---
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'main.login_page' # Куда перенаправлять неавторизованных

    # --- Регистрация маршрутов (Blueprint) ---
    from app.routes import main_bp
    app.register_blueprint(main_bp)

    # --- Создание таблиц в базе данных при первом запуске ---
    with app.app_context():
        from app.models import User
        db.create_all()

    return app

# --- Загрузчик пользователя для Flask-Login ---
@login_manager.user_loader
def load_user(user_id):
    """
    Вызывается автоматически при каждом запросе для восстановления объекта пользователя из сессии.
    """
    from app.models import User
    return User.query.get(int(user_id))