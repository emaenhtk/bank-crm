from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_login import login_user, logout_user, current_user
from app import db
from app.models import User, Task
from app.repositories.user_repository import UserRepository
from app.repositories.task_repository import TaskRepository
from app.services.notifier import send_notification_background
from app.services.ai_assistant import ask_ai, AIServiceError
import jwt
from datetime import datetime, timedelta
from functools import wraps

main_bp = Blueprint("main", __name__)
JWT_SECRET = "super-jwt-secret-key" # Должен совпадать с app/__init__.py

# --- Декоратор для проверки JWT ---
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        # Ищем токен в заголовке Authorization
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith('Bearer '):
                token = auth_header.split(" ")[1]

        if not token:
            return jsonify({'error': 'Токен отсутствует'}), 401

        try:
            # Расшифровываем токен
            data = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
            current_jwt_user = UserRepository.get_by_id(data['user_id'])
        except Exception as e:
            return jsonify({'error': 'Неверный или просроченный токен'}), 401

        return f(current_jwt_user, *args, **kwargs)
    return decorated

# --- HTML Страницы ---
@main_bp.route("/")
def index():
    return redirect(url_for('main.login_page'))

@main_bp.route("/login")
def login_page():
    return render_template("login.html")

@main_bp.route("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")

# --- Аутентификация (JWT) ---

@main_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get('username')
    password = data.get('password')

    # Используем наш новый репозиторий
    user = UserRepository.get_by_email(email)
    
    if user and user.check_password(password):
        # Генерируем JWT токен
        token = jwt.encode({
            'user_id': user.id,
            'role': user.role,
            'exp': datetime.utcnow() + timedelta(hours=1)
        }, JWT_SECRET, algorithm="HS256")

        # Для работы старых шаблонов (current_user) все равно логиним сессию
        login_user(user)

        return jsonify({"token": token, "role": user.role}), 200
    
    return jsonify({"error": "Неверный логин или пароль"}), 401

# --- Защищенные API (Требуют JWT) ---

@main_bp.route("/api/tasks", methods=["GET"])
@token_required
def get_tasks(current_user):
    # Используем репозиторий для получения задач
    tasks = TaskRepository.get_all()
    result = [{"id": t.id, "title": t.title, "status": t.status} for t in tasks]
    return jsonify(result)

@main_bp.route("/api/tasks/<int:task_id>", methods=["PUT"])
@token_required
def update_task_status(current_user, task_id):
    data = request.get_json()
    new_status = data.get('status')
    
    task = TaskRepository.update_status(task_id, new_status)
    
    if not task:
        return jsonify({"error": "Задача не найдена"}), 404

    # --- Запускаем фоновое уведомление ---
    # Сервер ответит сразу, а уведомление будет выполняться 2 секунды в фоне
    send_notification_background(f"Пользователь {current_user.email} изменил статус задачи '{task.title}' на {new_status}")

    return jsonify({"message": f"Статус изменен на {new_status}"}), 200

@main_bp.route("/api/chat", methods=["POST"])
@token_required
def chat(current_user):
    data = request.get_json(silent=True) or {}
    messages = data.get("messages")
    
    if not messages or not isinstance(messages, list):
        return jsonify({"error": "Поле messages обязательно и должно быть массивом"}), 400

    try:
        reply = ask_ai(messages)
        return jsonify({"reply": reply}), 200
    except AIServiceError as e:
        return jsonify({"error": str(e)}), 500