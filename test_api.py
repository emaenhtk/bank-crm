import pytest
from app import create_app, db
from app.models import User, Task

@pytest.fixture
def client():
    # Создаем приложение с тестовыми настройками
    app = create_app()
    app.config['TESTING'] = True
    # Используем базу в памяти
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False

    with app.app_context():
        # Очищаем базу перед каждым тестом
        db.drop_all() 
        db.create_all()
        
        # Создаем тестового админа
        admin = User(first_name="Test", last_name="Admin", email="testadmin@bank.ru", role="admin")
        admin.set_password("123")
        db.session.add(admin)
        db.session.commit()

    with app.test_client() as client:
        yield client
        # Очищаем после теста
        with app.app_context():
            db.drop_all()

def test_login_success(client):
    """Тест: Успешный вход"""
    response = client.post('/api/login', json={'username': 'testadmin@bank.ru', 'password': '123'})
    assert response.status_code == 200
    assert 'token' in response.json

def test_login_fail(client):
    """Тест: Неверный пароль"""
    response = client.post('/api/login', json={'username': 'testadmin@bank.ru', 'password': 'wrong'})
    assert response.status_code == 401

def test_create_task_unauthorized(client):
    """Тест: Создание задачи без токена (ошибка 401)"""
    response = client.post('/api/tasks', json={'title': 'Новая задача'})
    assert response.status_code == 401

def test_create_task_admin(client):
    """Тест: Создание задачи админом"""
    # Логинимся, чтобы получить токен
    login_response = client.post('/api/login', json={'username': 'testadmin@bank.ru', 'password': '123'})
    token = login_response.json['token']
    
    # Создаем задачу с токеном
    headers = {'Authorization': f'Bearer {token}'}
    response = client.post('/api/tasks', json={'title': 'Тестовая задача', 'status': 'todo'}, headers=headers)
    assert response.status_code == 201
    assert 'id' in response.json

def test_get_tasks_admin(client):
    """Тест: Получение списка задач"""
    login_response = client.post('/api/login', json={'username': 'testadmin@bank.ru', 'password': '123'})
    token = login_response.json['token']
    
    headers = {'Authorization': f'Bearer {token}'}
    response = client.get('/api/tasks', headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json, list)