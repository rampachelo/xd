from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """Модель пользователя (библиотекаря)"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.Enum('admin', 'librarian'), default='librarian')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Reader(db.Model):
    """Модель читателя"""
    __tablename__ = 'readers'
    
    id = db.Column(db.Integer, primary_key=True)
    library_card = db.Column(db.String(20), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    group_name = db.Column(db.String(20), nullable=False)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    address = db.Column(db.Text)
    registration_date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    status = db.Column(db.Enum('active', 'blocked'), default='active')
    
    # Связь с выданными книгами
    book_issues = db.relationship('BookIssue', backref='reader', lazy=True)
    
    @property
    def books_count(self):
        """Количество книг на руках"""
        return BookIssue.query.filter_by(
            reader_id=self.id, 
            status='issued'
        ).count()

class Book(db.Model):
    """Модель книги"""
    __tablename__ = 'books'
    
    id = db.Column(db.Integer, primary_key=True)
    isbn = db.Column(db.String(20), unique=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    publisher = db.Column(db.String(100))
    publication_year = db.Column(db.Integer)
    genre = db.Column(db.String(50))
    description = db.Column(db.Text)
    quantity = db.Column(db.Integer, default=1)
    available = db.Column(db.Integer, default=1)
    shelf_location = db.Column(db.String(50))
    
    # Связь с выдачами
    issues = db.relationship('BookIssue', backref='book', lazy=True)
    
    @property
    def status(self):
        """Статус книги"""
        if self.available > 0:
            return 'available'
        return 'issued'
    
    @property
    def status_text(self):
        """Текстовое представление статуса"""
        if self.available > 0:
            return 'Доступна'
        return 'Выдана'

class BookIssue(db.Model):
    """Модель выдачи книги"""
    __tablename__ = 'book_issues'
    
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    reader_id = db.Column(db.Integer, db.ForeignKey('readers.id'), nullable=False)
    issue_date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    due_date = db.Column(db.Date, nullable=False)
    return_date = db.Column(db.Date)
    status = db.Column(db.Enum('issued', 'returned', 'overdue'), default='issued')
    
    @property
    def is_overdue(self):
        """Проверка на просрочку"""
        if self.status == 'issued' and datetime.utcnow().date() > self.due_date:
            return True
        return False