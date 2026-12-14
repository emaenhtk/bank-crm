import os
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import jwt
from datetime import datetime, timedelta

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    
    # --- Настройки приложения ---
    app.config['SECRET_KEY'] = "dev-secret-key"
    app.config['JWT_SECRET_KEY'] = "super-jwt-secret-key"              
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)         

    # --- Настройка логирования ---
    # Создаем обработчик, который пишет в файл app.log (макс 10КБ, 1 бэкап)
    handler = RotatingFileHandler('app.log', maxBytes=10000, backupCount=1, encoding='utf-8')
    handler.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)
    # ----------------------------

    # Базовая директория проекта
    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(basedir, '..', 'bank_crm.db')}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join("app", "static", "uploads")

    # Создать папку загрузок, если её нет
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Инициализация расширений
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'main.login_page'

    from app.routes import main_bp
    app.register_blueprint(main_bp)

    # Создание таблиц при первом запуске
    with app.app_context():
        from app.models import User
        db.create_all()

    return app

# Загрузчик пользователя для Flask-Login
@login_manager.user_loader
def load_user(user_id):
    from app.models import User
    return User.query.get(int(user_id))