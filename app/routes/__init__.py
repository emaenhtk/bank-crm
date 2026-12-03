from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def index():
    return render_template("index.html")

# --- Маршруты для Аутентификации (API) ---

@main_bp.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({"error": "Нужны username и password"}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({"error": "Пользователь уже существует"}), 400

    user = User(username=data['username'], role=data.get('role', 'worker'))
    user.set_password(data['password']) # Хэшируем пароль!
    
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "Пользователь создан"}), 201

@main_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({"error": "Нужны username и password"}), 400
    
    user = User.query.filter_by(username=data['username']).first()
    if user and user.check_password(data['password']):
        login_user(user) # Создает сессию и ставит Cookie
        return jsonify({"message": "Успешный вход", "role": user.role}), 200
    
    return jsonify({"error": "Неверный логин или пароль"}), 401

@main_bp.route("/api/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return jsonify({"message": "Вы вышли"}), 200

# --- Защищенный маршрут для проверки (Админский) ---
# Этот маршрут доступен ТОЛЬКО пользователю с ролью 'admin'
from app.services.auth import role_required

@main_bp.route("/api/admin/data")
@login_required
@role_required('admin')
def admin_data():
    return jsonify({"message": "Это секретные данные администратора", "user": current_user.username})