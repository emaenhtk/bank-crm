import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_required

class Config:
    SECRET_KEY = "dev-secret-key"  # Обязательно для сессий!
    SQLALCHEMY_DATABASE_URI = "sqlite:///bank_crm.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join("app", "static", "uploads")

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'main.login' # Куда перенаправлять, если не авторизован

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    db.init_app(app)
    login_manager.init_app(app)

    from app.routes import main_bp
    app.register_blueprint(main_bp)

    with app.app_context():
        db.create_all() # Создаст таблицы в БД (включая users)
    return app
# Эта функция говорит Flask-Login, как загружать пользователя из БД по его ID
@login_manager.user_loader
def load_user(user_id):
    from app.models import User
    return User.query.get(int(user_id))