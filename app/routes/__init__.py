from flask import Blueprint, render_template, request, jsonify, redirect, url_for, current_app
from flask_login import login_user, logout_user, current_user
from app import db
from app.models import User, Task, Project
from app.repositories.user_repository import UserRepository
from app.repositories.task_repository import TaskRepository
from app.services.notifier import send_notification_background
from app.services.ai_assistant import ask_ai, AIServiceError
import jwt
from datetime import datetime, timedelta, timezone
from functools import wraps


main_bp = Blueprint("main", __name__)
JWT_SECRET = "super-jwt-secret-key" # Должен совпадать с app/__init__.py

# --- Декоратор для проверки JWT ---
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith('Bearer '):
                token = auth_header.split(" ")[1]

        if not token:
            return jsonify({'error': 'Токен отсутствует'}), 401

        try:
            data = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
            current_jwt_user = UserRepository.get_by_id(data['user_id'])
        except Exception:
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

@main_bp.route("/projects")
def projects_page():
    return render_template("projects.html")

# --- Аутентификация (JWT) ---
@main_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get('username')
    password = data.get('password')

    user = UserRepository.get_by_email(email)
    
    if user and user.check_password(password):
        token = jwt.encode({
            'user_id': user.id,
            'role': user.role,
            'exp': datetime.now(timezone.utc) + timedelta(hours=1)
        }, JWT_SECRET, algorithm="HS256")

        login_user(user)
        
        # --- Запись в лог об успешном входе ---
        current_app.logger.info(f"Успешный вход: {user.email} (Роль: {user.role})")
        
        return jsonify({"token": token, "role": user.role}), 200 
    
    # --- Запись в лог о неудачной попытке ---
    current_app.logger.warning(f"Неудачная попытка входа: {email}")
    return jsonify({"error": "Неверный логин или пароль"}), 401

# --- API Задач ---

@main_bp.route("/api/tasks", methods=["GET"])
@token_required
def get_tasks(current_user):
    assignee_id = request.args.get('assignee_id')

    if current_user.role == 'admin':
        if assignee_id:
            tasks = Task.query.filter_by(assignee_id=assignee_id).all()
        else:
            tasks = Task.query.all()
    else:
        tasks = Task.query.filter_by(assignee_id=current_user.id).all()

    result = []
    for t in tasks:
        user = User.query.get(t.assignee_id)
        assignee_name = f"{user.first_name} {user.last_name}" if user else "Не назначен"
        
        result.append({
            "id": t.id, 
            "title": t.title, 
            "status": t.status, 
            "assignee_id": t.assignee_id,
            "assignee_name": assignee_name
        })
    return jsonify(result)

@main_bp.route("/api/tasks", methods=["POST"])
@token_required
def create_task(current_user):
    # Создание новой задачи
    data = request.get_json()
    title = data.get('title')
    status = data.get('status', 'todo')
    # Определяем исполнителя: админ может выбрать любого, менеджер назначается сам
    assignee_id = data.get('assignee_id') if current_user.role == 'admin' else current_user.id

    if not title:
        return jsonify({"error": "Название обязательно"}), 400

    new_task = Task(title=title, status=status, assignee_id=assignee_id)
    db.session.add(new_task)
    db.session.commit()
    return jsonify({"message": "Задача создана", "id": new_task.id}), 201

@main_bp.route("/api/tasks/<int:task_id>", methods=["PUT"])
@token_required
def update_task_status(current_user, task_id):
    # Обновление статуса задачи
    data = request.get_json()
    new_status = data.get('status')

    # Обновляем статус через репозеторий
    task = TaskRepository.update_status(task_id, new_status)
    
    if not task:
        return jsonify({"error": "Задача не найдена"}), 404

    # Отправляем уведомление в фоновом режиме
    send_notification_background(f"Пользователь {current_user.email} изменил статус задачи '{task.title}' на {new_status}")
    return jsonify({"message": f"Статус изменен на {new_status}"}), 200

@main_bp.route("/api/tasks/<int:task_id>", methods=["DELETE"])
@token_required
def delete_task(current_user, task_id):
    task = Task.query.get(task_id)
    if not task:
        return jsonify({"error": "Задача не найдена"}), 404
    
    # Удалять может ТОЛЬКО админ
    if current_user.role != 'admin':
        return jsonify({"error": "Нет прав на удаление"}), 403

    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Задача удалена"}), 200

# --- API для получения пользователей (для выпадающего списка) ---
@main_bp.route("/api/users", methods=["GET"])
@token_required
def get_workers(current_user):
    # Отдаем всех, кроме админа, чтобы можно было назначить задачу
    users = User.query.filter(User.role != 'admin').all()
    result = [{"id": u.id, "name": f"{u.first_name} {u.last_name}"} for u in users]
    return jsonify(result)

# --- API для получения менеджеров (для создания проекта) ---
@main_bp.route("/api/managers", methods=["GET"])
@token_required
def get_managers(current_user):
    if current_user.role not in ['admin', 'manager']:
        return jsonify({"error": "Доступ запрещен"}), 403
    
    managers = User.query.filter(User.role.in_(['manager', 'admin'])).all()
    result = [{"id": u.id, "name": f"{u.first_name} {u.last_name}"} for u in managers]
    return jsonify(result)

# --- API для создания проекта ---
@main_bp.route("/api/projects", methods=["POST"])
@token_required
def create_project(current_user):
    if current_user.role not in ['admin', 'manager']:
        return jsonify({"error": "Доступ запрещен"}), 403
        
    data = request.get_json()
    title = data.get('title')
    description = data.get('description', '')
    manager_id = data.get('manager_id') if current_user.role == 'admin' else current_user.id

    if not title:
        return jsonify({"error": "Название проекта обязательно"}), 400
        
    new_project = Project(title=title, description=description, manager_id=manager_id)
    db.session.add(new_project)
    db.session.commit()
    return jsonify({"message": "Проект создан", "id": new_project.id}), 201

# --- API для получения проектов ---
@main_bp.route("/api/projects/<int:project_id>", methods=["DELETE"])
@token_required
def delete_project(current_user, project_id):
    # Удалять проекты может только админ
    if current_user.role != 'admin':
        return jsonify({"error": "Нет прав на удаление проекта"}), 403
        
    project = Project.query.get(project_id)
    if not project:
        return jsonify({"error": "Проект не найден"}), 404

    # Сначала удаляем задачи, привязанные к этому проекту (чтобы не было ошибки внешнего ключа)
    Task.query.filter_by(project_id=project_id).delete()
    
    db.session.delete(project)
    db.session.commit()
    return jsonify({"message": "Проект удален"}), 200

# --- API ИИ ---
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


@main_bp.route("/api/projects", methods=["GET"])
@token_required
def get_projects(current_user):
    # Получение списка проектов

    # RBAC: фильтрация проектов в зависимости от роли
    if current_user.role == 'admin':
        projects = Project.query.all()
    else:
        projects = Project.query.filter_by(manager_id=current_user.id).all()

    # Формирует ответ, подставляя описание по умолчанию, если его нет    
    result = [{
        "id": p.id, 
        "title": p.title, 
        "description": p.description or "Нет описания"
    } for p in projects]
    return jsonify(result)