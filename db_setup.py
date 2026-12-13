import os
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Text
from sqlalchemy.orm import declarative_base, sessionmaker
from werkzeug.security import generate_password_hash, check_password_hash

basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, 'bank_crm.db')
engine = create_engine(f'sqlite:///{db_path}')
Base = declarative_base()

class User(Base):
    """Пользователь системы."""
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    first_name = Column(String(255))
    last_name = Column(String(255))
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(255))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Project(Base):
    """Проект."""
    __tablename__ = 'projects'
    id = Column(Integer, primary_key=True)
    title = Column(String(255))
    description = Column(Text, nullable=True) # <-- Добавили описание
    manager_id = Column(Integer, ForeignKey('users.id'))

class Task(Base):
    """Задача."""
    __tablename__ = 'tasks'
    id = Column(Integer, primary_key=True)
    title = Column(String(255))
    status = Column(String(50), default='todo') 
    project_id = Column(Integer, ForeignKey('projects.id'))
    assignee_id = Column(Integer, ForeignKey('users.id'))

class Comment(Base):
    """Комментарий к задаче."""
    __tablename__ = 'comments'
    id = Column(Integer, primary_key=True)
    text = Column(Text)
    task_id = Column(Integer, ForeignKey('tasks.id'))
    author_id = Column(Integer, ForeignKey('users.id'))

# Создать таблицы
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

# Заполнить тестовыми данными, если база пуста
if not session.query(User).first():
    print("База пуста. Заполняем тестовыми данными...")

    # Пользователи
    admin = User(first_name="Главный", last_name="Админ", role="admin", email="admin@bank.ru")
    admin.set_password("123")
    
    manager1 = User(first_name="Иван", last_name="Иванов", role="manager", email="ivan@bank.ru")
    manager1.set_password("123")
    
    manager2 = User(first_name="Елена", last_name="Сидорова", role="manager", email="elena@bank.ru")
    manager2.set_password("123")
    
    dev1 = User(first_name="Петр", last_name="Петров", role="developer", email="petr@bank.ru")
    dev1.set_password("123")
    
    dev2 = User(first_name="Анна", last_name="Смирнова", role="tester", email="anna@bank.ru")
    dev2.set_password("123")
    
    dev3 = User(first_name="Алексей", last_name="Кузнецов", role="designer", email="alexey@bank.ru")
    dev3.set_password("123")
    
    session.add_all([admin, manager1, manager2, dev1, dev2, dev3])
    session.commit()

    # Проекты (по 3 для каждого менеджера, с описанием)
    p1 = Project(title="Разработка CRM-системы", description="Создание внутренней системы для банка", manager_id=manager1.id)
    p2 = Project(title="Внутренний портал", description="Портал для сотрудников", manager_id=manager1.id)
    p3 = Project(title="Аналитика данных", description="Модуль отчетов", manager_id=manager1.id)
    
    p4 = Project(title="Мобильное приложение", description="Мобильный банк", manager_id=manager2.id)
    p5 = Project(title="Банковский чат-бот", description="Бот для поддержки", manager_id=manager2.id)
    p6 = Project(title="Личный кабинет клиента", description="Новый ЛК", manager_id=manager2.id)
    
    session.add_all([p1, p2, p3, p4, p5, p6])
    session.commit()

    # Задачи (по 3 для каждого пользователя, кроме админа)
    tasks = []
    
    # Задачи для Ивана (manager1)
    tasks.append(Task(title="Проверить ТЗ по CRM", status="todo", project_id=p1.id, assignee_id=manager1.id))
    tasks.append(Task(title="Созвон с заказчиком", status="in-progress", project_id=p2.id, assignee_id=manager1.id))
    tasks.append(Task(title="Утвердить макет", status="done", project_id=p3.id, assignee_id=manager1.id))

    # Задачи для Елены (manager2)
    tasks.append(Task(title="Подготовить отчет за месяц", status="todo", project_id=p4.id, assignee_id=manager2.id))
    tasks.append(Task(title="Найм нового разработчика", status="in-progress", project_id=p5.id, assignee_id=manager2.id))
    tasks.append(Task(title="Обновить стратегию", status="done", project_id=p6.id, assignee_id=manager2.id))

    # Задачи для Петра (dev1)
    tasks.append(Task(title="Спроектировать БД", status="todo", project_id=p1.id, assignee_id=dev1.id))
    tasks.append(Task(title="Написать API", status="in-progress", project_id=p1.id, assignee_id=dev1.id))
    tasks.append(Task(title="Исправить баг", status="done", project_id=p1.id, assignee_id=dev1.id))
    
    # Задачи для Анны (dev2)
    tasks.append(Task(title="Тесты авторизации", status="in-progress", project_id=p1.id, assignee_id=dev2.id))
    tasks.append(Task(title="Тесты карточек", status="todo", project_id=p1.id, assignee_id=dev2.id))
    tasks.append(Task(title="Отчет по тестам", status="done", project_id=p1.id, assignee_id=dev2.id))
    
    # Задачи для Алексея (dev3)
    tasks.append(Task(title="Дизайн логина", status="done", project_id=p1.id, assignee_id=dev3.id))
    tasks.append(Task(title="Дизайн дашборда", status="in-progress", project_id=p1.id, assignee_id=dev3.id))
    tasks.append(Task(title="Мобильная версия", status="todo", project_id=p1.id, assignee_id=dev3.id))

    session.add_all(tasks)
    session.commit()

    # Комментарии
    comment1 = Comment(id=1, text="Макет готов, можно приступать к верстке.", task_id=tasks[0].id, author_id=dev1.id)
    comment2 = Comment(id=2, text="Отлично, жду код на проверку.", task_id=tasks[0].id, author_id=manager1.id)
    comment3 = Comment(id=3, text="Нашел баг при тестировании.", task_id=tasks[1].id, author_id=dev2.id)
    session.add_all([comment1, comment2, comment3])
    session.commit()

    print("База данных успешно создана и заполнена")
else:
    print("Данные уже существуют в базе.")

session.close()