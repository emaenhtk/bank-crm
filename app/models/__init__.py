from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    # Уникальный идентификатор пользователя (первичный ключ)
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(255))
    last_name = db.Column(db.String(255))
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='worker')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Project(db.Model):
    __tablename__ = 'projects'

    # Уникальный идентификатор проекта
    id = db.Column(db.Integer, primary_key=True)
    # Название проекта
    title = db.Column(db.String(255))
    # Внешний ключ на пользователя-руководителя проекта
    manager_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    # Связь с пользователем-менеджером
    # backref='managed_projects' позволяет получить все проекты менеджера через user.managed_projects
    manager = db.relationship('User', backref='managed_projects')

class Task(db.Model):
    __tablename__ = 'tasks'

    # Уникальный идентификатор задачи
    id = db.Column(db.Integer, primary_key=True)
    # Название задачи (обязательное поле)
    title = db.Column(db.String(255), nullable=False)
    # Статус задачи: по умолчанию 'todo' (к выполнению)
    status = db.Column(db.String(50), default='todo')
    # Внешний ключ на исполнителя задачи
    assignee_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    # Внешний ключ на проект, к которому относится задача
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'))

    # Связь с исполнителем. backref='tasks' - user.tasks
    assignee = db.relationship('User', backref='tasks')
    # Связь с проектом. backref='tasks' - project.tasks
    project = db.relationship('Project', backref='tasks')

class Comment(db.Model):
    __tablename__ = 'comments'

    # Уникальный идентификатор комментария
    id = db.Column(db.Integer, primary_key=True)
    # Текст комментария
    text = db.Column(db.Text)
    # Внешний ключ на задачу, к которой оставлен комментарий
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'))
    # Внешний ключ на автора комментария
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'))