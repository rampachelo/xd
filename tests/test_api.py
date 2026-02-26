import pytest
import json
from app import db, Reader, BookIssue
from datetime import datetime, timedelta

def test_reader_books_api(auth_client):
    """Тест API получения книг читателя"""
    response = auth_client.get('/api/reader/1/books')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert data['reader_name'] == 'Test Reader 1'
    assert len(data['books']) > 0
    assert 'title' in data['books'][0]
    assert 'author' in data['books'][0]

def test_reader_books_api_no_books(auth_client):
    """Тест API для читателя без книг"""
    response = auth_client.get('/api/reader/2/books')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert len(data['books']) == 0

def test_block_reader_api(auth_client):
    """Тест API блокировки читателя"""
    response = auth_client.post('/api/reader/1/block')
    assert response.status_code == 200
    
    reader = Reader.query.get(1)
    assert reader.status == 'blocked'

def test_unblock_reader_api(auth_client):
    """Тест API разблокировки читателя"""
    # Сначала блокируем
    auth_client.post('/api/reader/1/block')
    
    # Потом разблокируем
    response = auth_client.post('/api/reader/1/unblock')
    assert response.status_code == 200
    
    reader = Reader.query.get(1)
    assert reader.status == 'active'