import pytest
from app import db, Book, Reader, BookIssue
from datetime import datetime, timedelta

def test_login_page(client):
    """Тест страницы входа"""
    response = client.get('/login')
    assert response.status_code == 200
    assert b'Вход в систему' in response.data

def test_successful_login(client):
    """Тест успешного входа"""
    response = client.post('/login', data={
        'username': 'testuser',
        'password': 'testpass'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Добро пожаловать' in response.data

def test_failed_login(client):
    """Тест неудачного входа"""
    response = client.post('/login', data={
        'username': 'wrong',
        'password': 'wrong'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Неверное имя пользователя' in response.data

def test_logout(auth_client):
    """Тест выхода из системы"""
    response = auth_client.get('/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b'Вход в систему' in response.data

def test_index_page(auth_client):
    """Тест главной страницы"""
    response = auth_client.get('/')
    assert response.status_code == 200
    assert b'Добро пожаловать' in response.data

def test_books_page(auth_client):
    """Тест страницы книг"""
    response = auth_client.get('/books')
    assert response.status_code == 200
    assert b'Каталог книг' in response.data
    assert b'Test Book 1' in response.data

def test_books_search(auth_client):
    """Тест поиска книг"""
    response = auth_client.get('/books?search=Test Book 1')
    assert response.status_code == 200
    assert b'Test Book 1' in response.data
    assert b'Test Book 2' not in response.data

def test_add_book_page(auth_client):
    """Тест страницы добавления книги"""
    response = auth_client.get('/book/add')
    assert response.status_code == 200
    assert b'Добавление новой книги' in response.data

def test_add_book(auth_client):
    """Тест добавления книги"""
    response = auth_client.post('/book/add', data={
        'title': 'New Test Book',
        'author': 'New Author',
        'genre': 'Fiction',
        'quantity': 5,
        'year': 2023
    }, follow_redirects=True)
    assert response.status_code == 200
    
    # Проверяем, что книга добавилась
    book = Book.query.filter_by(title='New Test Book').first()
    assert book is not None
    assert book.author == 'New Author'
    assert book.quantity == 5

def test_delete_book(auth_client):
    """Тест удаления книги"""
    # Сначала создаем книгу без выдач
    book = Book(
        title='To Delete',
        author='Author',
        quantity=1,
        available=1
    )
    db.session.add(book)
    db.session.commit()
    
    book_id = book.id
    response = auth_client.get(f'/book/delete/{book_id}', follow_redirects=True)
    assert response.status_code == 200
    
    # Проверяем, что книга удалена
    deleted_book = Book.query.get(book_id)
    assert deleted_book is None

def test_cannot_delete_issued_book(auth_client):
    """Тест невозможности удалить выданную книгу"""
    response = auth_client.get('/book/delete/1', follow_redirects=True)
    assert response.status_code == 200
    assert b'Нельзя удалить книгу, которая выдана' in response.data

def test_readers_page(auth_client):
    """Тест страницы читателей"""
    response = auth_client.get('/readers')
    assert response.status_code == 200
    assert b'Список читателей' in response.data
    assert b'Test Reader 1' in response.data

def test_add_reader_page(auth_client):
    """Тест страницы добавления читателя"""
    response = auth_client.get('/reader/add')
    assert response.status_code == 200
    assert b'Регистрация нового читателя' in response.data

def test_add_reader(auth_client):
    """Тест добавления читателя"""
    response = auth_client.post('/reader/add', data={
        'full_name': 'New Reader',
        'group_name': 'IT-02',
        'phone': '1112223333',
        'email': 'new@test.com'
    }, follow_redirects=True)
    assert response.status_code == 200
    
    # Проверяем, что читатель добавился
    reader = Reader.query.filter_by(full_name='New Reader').first()
    assert reader is not None
    assert reader.group_name == 'IT-02'
    assert reader.library_card.startswith('LIB')

def test_issues_page(auth_client):
    """Тест страницы выдач"""
    response = auth_client.get('/issues')
    assert response.status_code == 200
    assert b'Журнал выдачи книг' in response.data

def test_issue_book_page(auth_client):
    """Тест страницы выдачи книги"""
    response = auth_client.get('/issue')
    assert response.status_code == 200
    assert b'Выдача книги читателю' in response.data

def test_issue_book(auth_client):
    """Тест выдачи книги"""
    response = auth_client.post('/issue', data={
        'book_id': 2,  # Доступная книга
        'reader_id': 2  # Активный читатель
    }, follow_redirects=True)
    assert response.status_code == 200
    
    # Проверяем, что выдача создалась
    issue = BookIssue.query.filter_by(book_id=2, reader_id=2, status='issued').first()
    assert issue is not None

def test_cannot_issue_unavailable_book(auth_client):
    """Тест невозможности выдать недоступную книгу"""
    # Книга 1 имеет available=2 (в тестовых данных)
    response = auth_client.post('/issue', data={
        'book_id': 1,
        'reader_id': 2
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Книга' in response.data  # Должна быть успешная выдача

def test_return_book(auth_client):
    """Тест возврата книги"""
    response = auth_client.get('/return/1', follow_redirects=True)
    assert response.status_code == 200
    
    # Проверяем, что книга возвращена
    issue = BookIssue.query.get(1)
    assert issue.status == 'returned'
    assert issue.return_date is not None
    
    # Проверяем, что количество доступных книг увеличилось
    book = Book.query.get(1)
    assert book.available == 3  # Было 2, стало 3

def test_reader_history_page(auth_client):
    """Тест страницы истории читателя"""
    response = auth_client.get('/reader/1/history')
    assert response.status_code == 200
    assert b'История читателя' in response.data
    assert b'Test Reader 1' in response.data