from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User
from app.services.auth import role_required

main_bp = Blueprint("main", __name__)

# --- HTML Страницы ---

@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard_page'))
    return redirect(url_for('main.login_page'))

@main_bp.route("/login")
def login_page():
    return render_template("login.html")

@main_bp.route("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")

@main_bp.route("/admin")
def admin_page():
    return render_template("admin.html")

@main_bp.route("/chat")
def chat_page():
    return render_template("chat.html")

@main_bp.route("/ai")
def ai_page():
    return render_template("ai.html")


# --- API Аутентификации ---

@main_bp.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({"error": "Нужны email и password"}), 400
    
    if User.query.filter_by(email=data['username']).first():
        return jsonify({"error": "Пользователь уже существует"}), 400

    user = User(
        first_name=data.get('first_name', 'Новый'),
        last_name=data.get('last_name', 'Сотрудник'),
        email=data['username'], 
        role=data.get('role', 'worker')
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "Пользователь создан"}), 201

@main_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({"error": "Нужны email и password"}), 400
    
    # ИСПРАВЛЕНО! Теперь ищем по EMAIL
    user = User.query.filter_by(email=data['username']).first()
    
    if user and user.check_password(data['password']):
        login_user(user)
        return jsonify({"message": "Успешный вход", "role": user.role}), 200
    
    return jsonify({"error": "Неверный логин или пароль"}), 401

@main_bp.route("/api/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return jsonify({"message": "Вы вышли"}), 200

# --- Защищенный маршрут (Админ) ---
@main_bp.route("/api/admin/data")
@login_required
@role_required('admin')
def admin_data():
    return jsonify({"message": "Это секретные данные администратора", "user": current_user.email})

# --- API для Задач (Канбан) ---

@main_bp.route("/api/tasks", methods=["GET"])
@login_required
def get_tasks():
    # Пока возвращаем тестовые задачи (в реальном проекте тут будет запрос к БД)
    tasks = [
        {"id": 1, "title": "Спроектировать базу данных", "status": "todo"},
        {"id": 2, "title": "Написать тесты для API", "status": "in-progress"},
        {"id": 3, "title": "Разработать дизайн личного кабинета", "status": "done"}
    ]
    return jsonify(tasks)

@main_bp.route("/api/tasks/<int:task_id>", methods=["PUT"])
@login_required
def update_task_status(task_id):
    data = request.get_json()
    new_status = data.get('status')
    # Тут в реальном проекте мы бы обновляли задачу в БД:
    # task = Task.query.get(task_id)
    # task.status = new_status
    # db.session.commit()
    
    # Пока просто возвращаем успех
    return jsonify({"message": f"Статус задачи {task_id} изменен на {new_status}"}), 200