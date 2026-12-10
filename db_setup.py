import os
from sqlalchemy import create_engine, Column, Integer, BigInteger, String, ForeignKey, Text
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
        """Проверить пароль по хэшу."""
        return check_password_hash(self.password_hash, password)

class Project(Base):
    """Проект."""
    __tablename__ = 'projects'
    id = Column(BigInteger, primary_key=True)
    title = Column(String(255))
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
    id = Column(BigInteger, primary_key=True)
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

    # Проекты
    project1 = Project(id=1, title="Разработка CRM-системы", manager_id=manager1.id)
    project2 = Project(id=2, title="Мобильное приложение", manager_id=manager2.id)
    session.add_all([project1, project2])
    session.commit()

    # Задачи
    task1 = Task(title="Спроектировать базу данных", status="todo", project_id=project1.id, assignee_id=dev1.id)
    task2 = Task(title="Написать тесты для API", status="in-progress", project_id=project1.id, assignee_id=dev2.id)
    task3 = Task(title="Разработать дизайн личного кабинета", status="done", project_id=project1.id, assignee_id=dev3.id)
    task4 = Task(title="Сверстать главный экран", status="todo", project_id=project2.id, assignee_id=dev3.id)
    task5 = Task(title="Настроить авторизацию по номеру", status="in-progress", project_id=project2.id, assignee_id=dev1.id)

    session.add_all([task1, task2, task3, task4, task5])

    session.commit()

    # Комментарии
    comment1 = Comment(id=1, text="Макет готов, можно приступать к верстке.", task_id=task1.id, author_id=dev1.id)
    comment2 = Comment(id=2, text="Отлично, жду код на проверку.", task_id=task1.id, author_id=manager1.id)
    comment3 = Comment(id=3, text="Нашел баг при тестировании.", task_id=task2.id, author_id=dev2.id)
    session.add_all([comment1, comment2, comment3])
    session.commit()

    print("База данных успешно создана и заполнена")
else:
    print("Данные уже существуют в базе.")

session.close()