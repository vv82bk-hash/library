"""Тесты для модуля database.py и report_generator.py."""
import pytest
import database as db
from report_generator import generate_report


@pytest.fixture
def conn():
    """Фикстура: временная база в памяти."""
    c = db.connect(":memory:")
    db.init(c)
    yield c
    c.close()


# ---------- CRUD ----------
def test_add(conn):
    assert db.add(conn, "Пушкин", "Онегин", 1833, "Роман") == 1
    assert len(db.all_books(conn)) == 1

def test_delete(conn):
    db.add(conn, "Автор", "Книга", 2000, "Жанр")
    db.delete(conn, 1)
    assert db.all_books(conn) == []

def test_update(conn):
    db.add(conn, "Автор", "Старое", 2000, "Жанр")
    db.update(conn, 1, "Автор", "Новое", 2001, "Жанр")
    assert db.all_books(conn)[0]["title"] == "Новое"

# ---------- ПОИСК ----------
def test_search_case(conn):
    db.add(conn, "Пушкин", "Онегин", 1833, "Роман")
    assert len(db.search(conn, "пушкин")) == 1
    assert len(db.search(conn, "ПУШКИН")) == 1

def test_search_empty(conn):
    db.add(conn, "Автор", "Книга", 2000, "Жанр")
    assert len(db.search(conn, "")) == 1

def test_search_no_match(conn):
    db.add(conn, "Автор", "Книга", 2000, "Жанр")
    assert db.search(conn, "xyz") == []

# ---------- СТАТИСТИКА ----------
def test_stats(conn):
    db.add(conn, "Пушкин", "Онегин", 1833, "Роман")
    db.add(conn, "Лермонтов", "Мцыри", 1840, "Поэма")
    s = db.stats(conn)
    assert s["total"] == 2
    assert len(s["by_genre"]) == 2
    assert len(s["by_author"]) == 2

# ---------- ОТЧЁТ ----------
def test_report(tmp_path):
    stats = {"total": 2, "by_genre": [{"genre": "Роман", "count": 2}],
             "by_author": [{"author": "Пушкин", "count": 2}]}
    f = tmp_path / "report.txt"
    generate_report(stats, str(f))
    assert f.exists()
    content = f.read_text(encoding="utf-8")
    assert "ОТЧЁТ" in content and "Роман" in content