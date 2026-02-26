import pytest
from app import db, User, Reader, Book, BookIssue
from datetime import datetime, timedelta

def test_user_model():
    """Тест модели пользователя"""
    user = User(
        username='testuser',
        password='testpass',
        full_name='Test User',
        role='admin'
    )
    assert user.username == 'testuser'
    assert user.full_name == 'Test User'
    assert user.role == 'admin'

def test_reader_model():
    """Тест модели читателя"""
    reader = Reader(
        library_card='TEST001',
        full_name='Test Reader',
        group_name='IT-01',
        phone='1234567890',
        email='test@test.com'
    )
    assert reader.library_card == 'TEST001'
    assert reader.group_name == 'IT-01'
    assert reader.status == 'active'

def test_book_model():
    """Тест модели книги"""
    book = Book(
        title='Test Book',
        author='Test Author',
        quantity=3,
        available=2
    )
    assert book.title == 'Test Book'
    assert book.status == 'available'
    assert book.status_text == 'Доступна'
    
    # Тест недоступной книги
    book.available = 0
    assert book.status == 'issued'
    assert book.status_text == 'Выдана'

def test_book_issue_model():
    """Тест модели выдачи"""
    issue = BookIssue(
        issue_date=datetime.utcnow().date(),
        due_date=datetime.utcnow().date() + timedelta(days=14),
        status='issued'
    )
    assert issue.status == 'issued'
    assert not issue.is_overdue
    
    # Тест просрочки
    issue.due_date = datetime.utcnow().date() - timedelta(days=1)
    assert issue.is_overdue