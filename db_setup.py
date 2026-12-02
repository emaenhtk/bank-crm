from sqlalchemy import create_engine, Column, Integer, BigInteger, String, ForeignKey, Text
from sqlalchemy.orm import declarative_base, sessionmaker

# 1. Настройка подключения к SQLite
engine = create_engine('sqlite:///crm.db')
Base = declarative_base()

# 2. Описание таблиц 
class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    first_name = Column(String(255))
    last_name = Column(String(255))
    role = Column(String(255))

class Project(Base):
    __tablename__ = 'projects'
    id = Column(BigInteger, primary_key=True)
    title = Column(String(255))
    manager_id = Column(Integer, ForeignKey('users.id'))

class Task(Base):
    __tablename__ = 'tasks'
    id = Column(Integer, primary_key=True)
    title = Column(String(255))
    project_id = Column(Integer, ForeignKey('projects.id'))
    assignee_id = Column(Integer, ForeignKey('users.id'))

class Comment(Base):
    __tablename__ = 'comments'
    id = Column(BigInteger, primary_key=True)
    text = Column(Text)
    task_id = Column(Integer, ForeignKey('tasks.id'))
    author_id = Column(Integer, ForeignKey('users.id'))

# 3. Создаем таблицы в базе данных
Base.metadata.create_all(engine)

# 4. Наполняем базу тестовыми данными
Session = sessionmaker(bind=engine)
session = Session()

# Проверяем, есть ли уже данные (чтобы не дублировать)
if not session.query(User).first():
    print("База пуста. Заполняем тестовыми данными...")

    # Создаем пользователей
    # 2 Менеджера
    manager1 = User(first_name="Иван", last_name="Иванов", role="manager")
    manager2 = User(first_name="Елена", last_name="Сидорова", role="manager")
    # 3 Исполнителя
    dev1 = User(first_name="Петр", last_name="Петров", role="developer")
    dev2 = User(first_name="Анна", last_name="Смирнова", role="tester")
    dev3 = User(first_name="Алексей", last_name="Кузнецов", role="designer")
    
    session.add_all([manager1, manager2, dev1, dev2, dev3])
    session.commit()

    # Создаем проекты
    # Проект 1 (Менеджер Иван)
    project1 = Project(id=1, title="Разработка CRM-системы", manager_id=manager1.id)
    # Проект 2 (Менеджер Елена)
    project2 = Project(id=2, title="Мобильное приложение", manager_id=manager2.id)
    
    session.add_all([project1, project2])
    session.commit()

    # Создаем задачи
    # Задачи для Проекта 1
    task1 = Task(title="Спроектировать базу данных", project_id=project1.id, assignee_id=dev1.id)
    task2 = Task(title="Написать тесты для API", project_id=project1.id, assignee_id=dev2.id)
    task3 = Task(title="Разработать дизайн личного кабинета", project_id=project1.id, assignee_id=dev3.id)
    
    # Задачи для Проекта 2
    task4 = Task(title="Сверстать главный экран", project_id=project2.id, assignee_id=dev3.id)
    task5 = Task(title="Настроить авторизацию по номеру", project_id=project2.id, assignee_id=dev1.id)

    session.add_all([task1, task2, task3, task4, task5])
    session.commit()

    # Создаем комментарии
    # Комментарии к задаче 1
    comment1 = Comment(id=1, text="Макет готов, можно приступать к верстке.", task_id=task1.id, author_id=dev1.id)
    comment2 = Comment(id=2, text="Отлично, жду код на проверку.", task_id=task1.id, author_id=manager1.id)
    # Комментарии к задаче 2
    comment3 = Comment(id=3, text="Нашел баг при тестировании.", task_id=task2.id, author_id=dev2.id)
    
    session.add_all([comment1, comment2, comment3])
    session.commit()

    print("База данных успешно создана и заполнена тестовыми данными!")
else:
    print("Данные уже существуют в базе.")

session.close()