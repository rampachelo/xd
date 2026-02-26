import pytest
from app import db, Book, Reader, BookIssue
from datetime import datetime, timedelta

def test_full_book_workflow(auth_client):
    """Тест полного цикла работы с книгой"""
    
    # 1. Добавляем книгу
    auth_client.post('/book/add', data={
        'title': 'Integration Test Book',
        'author': 'Test Author',
        'genre': 'Science',
        'quantity': 2,
        'year': 2023
    })
    
    book = Book.query.filter_by(title='Integration Test Book').first()
    assert book is not None
    assert book.available == 2
    
    # 2. Выдаем книгу
    auth_client.post('/issue', data={
        'book_id': book.id,
        'reader_id': 1
    })
    
    # Проверяем выдачу
    issue = BookIssue.query.filter_by(book_id=book.id, reader_id=1, status='issued').first()
    assert issue is not None
    assert book.available == 1
    
    # 3. Возвращаем книгу
    auth_client.get(f'/return/{issue.id}')
    
    # Проверяем возврат
    updated_issue = BookIssue.query.get(issue.id)
    assert updated_issue.status == 'returned'
    assert updated_issue.return_date is not None
    assert book.available == 2

def test_reader_borrowing_limit(auth_client):
    """Тест лимита книг у читателя"""
    
    # Пытаемся выдать вторую книгу тому же читателю
    auth_client.post('/issue', data={
        'book_id': 2,
        'reader_id': 1
    })
    
    # Проверяем, что у читателя теперь 2 книги
    active_issues = BookIssue.query.filter_by(reader_id=1, status='issued').count()
    assert active_issues == 2

def test_overdue_detection(auth_client):
    """Тест определения просроченных книг"""
    
    # Создаем просроченную выдачу
    overdue_issue = BookIssue(
        book_id=2,
        reader_id=2,
        issue_date=datetime.utcnow().date() - timedelta(days=20),
        due_date=datetime.utcnow().date() - timedelta(days=6),
        status='issued'
    )
    db.session.add(overdue_issue)
    db.session.commit()
    
    # Проверяем через API
    response = auth_client.get('/api/reader/2/books')
    data = json.loads(response.data)
    
    overdue_books = [b for b in data['books'] if b.get('overdue')]
    assert len(overdue_books) > 0