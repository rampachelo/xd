import pytest
import os
import tempfile
from app import app, db, User, Reader, Book, BookIssue
from datetime import datetime, timedelta

@pytest.fixture
def client():
    """Создает тестовый клиент с временной БД"""
    db_fd, db_path = tempfile.mkstemp()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['SERVER_NAME'] = 'localhost.localdomain'
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            _populate_test_data()
        yield client
    
    os.close(db_fd)
    os.unlink(db_path)

def _populate_test_data():
    """Заполняет тестовыми данными"""
    # Создаем тестового пользователя
    user = User(
        username='testuser',
        password='testpass',
        full_name='Test User',
        role='admin'
    )
    db.session.add(user)
    
    # Создаем тестовые книги
    book1 = Book(
        title='Test Book 1',
        author='Test Author 1',
        genre='Fiction',
        quantity=3,
        available=2,
        publication_year=2020
    )
    book2 = Book(
        title='Test Book 2',
        author='Test Author 2',
        genre='Science',
        quantity=2,
        available=2,
        publication_year=2021
    )
    db.session.add_all([book1, book2])
    
    # Создаем тестовых читателей
    reader1 = Reader(
        library_card='TEST001',
        full_name='Test Reader 1',
        group_name='IT-01',
        phone='1234567890',
        status='active'
    )
    reader2 = Reader(
        library_card='TEST002',
        full_name='Test Reader 2',
        group_name='CS-02',
        phone='0987654321',
        status='active'
    )
    db.session.add_all([reader1, reader2])
    
    # Создаем тестовую выдачу
    issue = BookIssue(
        book_id=1,
        reader_id=1,
        issue_date=datetime.utcnow().date() - timedelta(days=5),
        due_date=datetime.utcnow().date() + timedelta(days=9),
        status='issued'
    )
    db.session.add(issue)
    
    db.session.commit()

@pytest.fixture
def auth_client(client):
    """Клиент с авторизацией"""
    client.post('/login', data={
        'username': 'testuser',
        'password': 'testpass'
    })
    return client