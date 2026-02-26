from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import os
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Модели данных
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)  # В реальном проекте храните хеш
    full_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), default='librarian')

class Reader(db.Model):
    __tablename__ = 'readers'
    id = db.Column(db.Integer, primary_key=True)
    library_card = db.Column(db.String(20), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    group_name = db.Column(db.String(20), nullable=False)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    address = db.Column(db.Text)
    registration_date = db.Column(db.Date, default=datetime.utcnow)
    status = db.Column(db.String(20), default='active')
    
    # Связь с выданными книгами
    issues = db.relationship('BookIssue', backref='reader', lazy=True)

class Book(db.Model):
    __tablename__ = 'books'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    isbn = db.Column(db.String(20))
    publisher = db.Column(db.String(100))
    publication_year = db.Column(db.Integer)
    genre = db.Column(db.String(50))
    description = db.Column(db.Text)
    quantity = db.Column(db.Integer, default=1)
    available = db.Column(db.Integer, default=1)
    
    # Связь с выдачами
    issues = db.relationship('BookIssue', backref='book', lazy=True)
    
    @property
    def status(self):
        return 'available' if self.available > 0 else 'issued'
    
    @property
    def status_text(self):
        return 'Доступна' if self.available > 0 else 'Выдана'

class BookIssue(db.Model):
    __tablename__ = 'book_issues'
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    reader_id = db.Column(db.Integer, db.ForeignKey('readers.id'), nullable=False)
    issue_date = db.Column(db.Date, default=datetime.utcnow)
    due_date = db.Column(db.Date, nullable=False)
    return_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='issued')

# Декоратор для проверки авторизации
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Пожалуйста, войдите в систему', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Создание таблиц и тестовых данных
with app.app_context():
    db.create_all()
    
    # Создание тестового пользователя
    if User.query.count() == 0:
        admin = User(
            username='admin',
            password='admin123',
            full_name='Администратор',
            role='admin'
        )
        db.session.add(admin)
    
    # Добавление тестовых книг
    if Book.query.count() == 0:
        test_books = [
            Book(title='Война и мир', author='Лев Толстой', genre='Роман', 
                 quantity=5, available=3, publication_year=1869),
            Book(title='Преступление и наказание', author='Федор Достоевский', 
                 genre='Роман', quantity=3, available=2, publication_year=1866),
            Book(title='Мастер и Маргарита', author='Михаил Булгаков', 
                 genre='Роман', quantity=4, available=4, publication_year=1967),
            Book(title='Евгений Онегин', author='Александр Пушкин', 
                 genre='Поэзия', quantity=2, available=2, publication_year=1833),
            Book(title='Тихий Дон', author='Михаил Шолохов', 
                 genre='Роман', quantity=3, available=3, publication_year=1940),
        ]
        for book in test_books:
            db.session.add(book)
    
    # Добавление тестовых читателей
    if Reader.query.count() == 0:
        test_readers = [
            Reader(library_card='LIB001', full_name='Петров Алексей Александрович', 
                   group_name='ИТ-31', phone='+7(999)123-45-67', email='petrov@mail.ru'),
            Reader(library_card='LIB002', full_name='Сидорова Мария Ивановна', 
                   group_name='ЭК-22', phone='+7(999)234-56-78', email='sidorova@mail.ru'),
            Reader(library_card='LIB003', full_name='Иванов Дмитрий Сергеевич', 
                   group_name='ПД-41', phone='+7(999)345-67-89', email='ivanov@mail.ru'),
            Reader(library_card='LIB004', full_name='Козлова Елена Владимировна', 
                   group_name='БУ-31', phone='+7(999)456-78-90', email='kozlova@mail.ru'),
        ]
        for reader in test_readers:
            db.session.add(reader)
    
    # Добавление тестовых выдач
    if BookIssue.query.count() == 0:
        # Выдача книг некоторым читателям
        issue1 = BookIssue(
            book_id=2,  # Преступление и наказание
            reader_id=1,  # Петров
            issue_date=datetime.utcnow().date() - timedelta(days=5),
            due_date=datetime.utcnow().date() + timedelta(days=9)
        )
        
        issue2 = BookIssue(
            book_id=1,  # Война и мир
            reader_id=2,  # Сидорова
            issue_date=datetime.utcnow().date() - timedelta(days=10),
            due_date=datetime.utcnow().date() + timedelta(days=4)
        )
        
        # Уменьшаем количество доступных книг
        book2 = Book.query.get(2)
        book2.available -= 1
        book1 = Book.query.get(1)
        book1.available -= 1
        
        db.session.add(issue1)
        db.session.add(issue2)
    
    db.session.commit()
    print("База данных успешно инициализирована")

# Маршруты
@app.route('/')
@login_required
def index():
    books_count = Book.query.count()
    readers_count = Reader.query.count()
    issues_count = BookIssue.query.filter_by(status='issued').count()
    recent_books = Book.query.order_by(Book.id.desc()).limit(5).all()
    
    return render_template('index.html',
                         books_count=books_count,
                         readers_count=readers_count,
                         issues_count=issues_count,
                         recent_books=recent_books,
                         now=datetime.now(),
                         user=session.get('user_name'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username, password=password).first()
        
        if user:
            session['user_id'] = user.id
            session['user_name'] = user.full_name
            session['user_role'] = user.role
            flash(f'Добро пожаловать, {user.full_name}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Неверное имя пользователя или пароль', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('login'))

@app.route('/books')
@login_required
def books():
    search = request.args.get('search', '')
    
    if search:
        books = Book.query.filter(
            db.or_(
                Book.title.contains(search),
                Book.author.contains(search)
            )
        ).all()
    else:
        books = Book.query.all()
    
    return render_template('books.html', books=books, search=search)

@app.route('/book/add', methods=['GET', 'POST'])
@login_required
def add_book():
    if request.method == 'POST':
        book = Book(
            title=request.form['title'],
            author=request.form['author'],
            isbn=request.form.get('isbn'),
            publisher=request.form.get('publisher'),
            publication_year=int(request.form.get('year')) if request.form.get('year') else None,
            genre=request.form.get('genre'),
            description=request.form.get('description'),
            quantity=int(request.form.get('quantity', 1)),
            available=int(request.form.get('quantity', 1))
        )
        
        db.session.add(book)
        db.session.commit()
        flash('Книга успешно добавлена', 'success')
        return redirect(url_for('books'))
    
    return render_template('add_book.html')

@app.route('/book/delete/<int:id>')
@login_required
def delete_book(id):
    book = Book.query.get_or_404(id)
    
    # Проверка, выдана ли книга
    if BookIssue.query.filter_by(book_id=id, status='issued').first():
        flash('Нельзя удалить книгу, которая выдана читателям', 'danger')
        return redirect(url_for('books'))
    
    db.session.delete(book)
    db.session.commit()
    flash('Книга удалена', 'success')
    return redirect(url_for('books'))

@app.route('/readers')
@login_required
def readers():
    readers = Reader.query.all()
    # Добавьте эту строку - передаем текущую дату в шаблон
    from datetime import datetime
    return render_template('readers.html', readers=readers, now=datetime.utcnow().date())

@app.route('/reader/add', methods=['GET', 'POST'])
@login_required
def add_reader():
    if request.method == 'POST':
        # Генерация номера читательского билета
        last_reader = Reader.query.order_by(Reader.id.desc()).first()
        if last_reader and last_reader.library_card:
            last_num = int(last_reader.library_card[3:])
        else:
            last_num = 0
        new_num = f"LIB{str(last_num + 1).zfill(3)}"
        
        reader = Reader(
            library_card=new_num,
            full_name=request.form['full_name'],
            group_name=request.form['group_name'],
            phone=request.form.get('phone'),
            email=request.form.get('email'),
            registration_date=datetime.utcnow().date()
        )
        
        db.session.add(reader)
        db.session.commit()
        flash('Читатель успешно зарегистрирован', 'success')
        return redirect(url_for('readers'))
    
    return render_template('add_reader.html')

@app.route('/issues')
@login_required
def issues():
    filter_by = request.args.get('filter', 'all')
    
    # Базовый запрос
    query = BookIssue.query
    
    # Применяем фильтры
    if filter_by == 'active':
        query = query.filter_by(status='issued')
    elif filter_by == 'returned':
        query = query.filter_by(status='returned')
    elif filter_by == 'overdue':
        query = query.filter(
            BookIssue.status == 'issued',
            BookIssue.due_date < datetime.utcnow().date()
        )
    
    # Получаем все выдачи с сортировкой
    issues = query.order_by(BookIssue.issue_date.desc()).all()
    
    # Статистика
    total_issues = BookIssue.query.count()
    active_issues = BookIssue.query.filter_by(status='issued').count()
    returned_issues = BookIssue.query.filter_by(status='returned').count()
    overdue_issues = BookIssue.query.filter(
        BookIssue.status == 'issued',
        BookIssue.due_date < datetime.utcnow().date()
    ).count()
    
    return render_template('issues.html',
                         issues=issues,
                         total_issues=total_issues,
                         active_issues=active_issues,
                         returned_issues=returned_issues,
                         overdue_issues=overdue_issues,
                         filter_by=filter_by,
                         now=datetime.utcnow().date())

@app.route('/reader/<int:reader_id>/history')
@login_required
def reader_history(reader_id):
    reader = Reader.query.get_or_404(reader_id)
    
    # Получаем все выдачи для этого читателя
    history = BookIssue.query.filter_by(reader_id=reader_id)\
                             .order_by(BookIssue.issue_date.desc())\
                             .all()
    
    # Активные выдачи
    active_issues = [i for i in history if i.status == 'issued']
    
    # Просроченные
    overdue_count = BookIssue.query.filter(
        BookIssue.reader_id == reader_id,
        BookIssue.status == 'issued',
        BookIssue.due_date < datetime.utcnow().date()
    ).count()
    
    return render_template('reader_history.html',
                         reader=reader,
                         history=history,
                         active_issues=active_issues,
                         active_count=len(active_issues),
                         overdue_count=overdue_count,
                         now=datetime.utcnow().date())

@app.route('/issue', methods=['GET', 'POST'])
@login_required
def issue_book():
    if request.method == 'POST':
        book_id = request.form['book_id']
        reader_id = request.form['reader_id']
        
        book = Book.query.get(book_id)
        reader = Reader.query.get(reader_id)
        
        if not book or not reader:
            flash('Книга или читатель не найдены', 'danger')
        elif book.available < 1:
            flash('Нет доступных экземпляров книги', 'danger')
        elif reader.status == 'blocked':
            flash('Читатель заблокирован', 'danger')
        else:
            # Проверка, не должна ли быть книга уже возвращена
            issue = BookIssue(
                book_id=book_id,
                reader_id=reader_id,
                issue_date=datetime.utcnow().date(),
                due_date=datetime.utcnow().date() + timedelta(days=14)
            )
            
            book.available -= 1
            
            db.session.add(issue)
            db.session.commit()
            flash(f'Книга "{book.title}" выдана читателю {reader.full_name}', 'success')
        
        return redirect(url_for('issues'))
    
    books = Book.query.filter(Book.available > 0).all()
    readers = Reader.query.filter_by(status='active').all()
    return render_template('issue_book.html', books=books, readers=readers)

@app.route('/return/<int:issue_id>')
@login_required
def return_book(issue_id):
    issue = BookIssue.query.get_or_404(issue_id)
    
    if issue.status == 'returned':
        flash('Книга уже возвращена', 'warning')
    else:
        issue.status = 'returned'
        issue.return_date = datetime.utcnow().date()
        issue.book.available += 1
        db.session.commit()
        flash(f'Книга "{issue.book.title}" успешно возвращена', 'success')
    
    # Возвращаем на предыдущую страницу
    referrer = request.referrer
    if referrer and 'reader' in referrer:
        return redirect(referrer)
    return redirect(url_for('issues'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)