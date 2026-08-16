"""
Модуль для работы с базой данных SQLite.
Содержит функции для CRUD-операций, поиска и статистики.
Поиск реализован на стороне Python для гарантированной работы с кириллицей.
"""
import sqlite3

DB = "library.db"


def connect(db_name=DB):
    """Создаёт соединение с базой данных."""
    conn = sqlite3.connect(db_name)
    conn.row_factory = sqlite3.Row  # Доступ к колонкам по имени
    return conn


def init(conn):
    """Создаёт таблицу books, если её нет."""
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author TEXT NOT NULL,
            title TEXT NOT NULL,
            year INTEGER,
            genre TEXT
        )
    """)
    conn.commit()


# ---------- CRUD ----------

def add(conn, author, title, year, genre):
    """Добавляет книгу. Возвращает id новой записи."""
    cur = conn.execute(
        "INSERT INTO books (author, title, year, genre) VALUES (?,?,?,?)",
        (author, title, year, genre)
    )
    conn.commit()
    return cur.lastrowid


def delete(conn, book_id):
    """Удаляет книгу по id."""
    conn.execute("DELETE FROM books WHERE id=?", (book_id,))
    conn.commit()


def update(conn, book_id, author, title, year, genre):
    """Обновляет все поля книги по id."""
    conn.execute(
        "UPDATE books SET author=?, title=?, year=?, genre=? WHERE id=?",
        (author, title, year, genre, book_id)
    )
    conn.commit()


# ---------- ЧТЕНИЕ ----------

def all_books(conn):
    """Возвращает все книги, отсортированные по автору и названию."""
    cur = conn.execute("SELECT * FROM books ORDER BY author, title")
    return [dict(row) for row in cur.fetchall()]

# ---------- СТАТИСТИКА ----------

def stats(conn):
    """
    Собирает статистику:
    - общее количество книг
    - распределение по жанрам
    - распределение по авторам
    """
    total = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]

    by_genre = [
        {"genre": r["genre"] or "без жанра", "count": r["cnt"]}
        for r in conn.execute(
            "SELECT genre, COUNT(*) as cnt FROM books GROUP BY genre ORDER BY cnt DESC"
        )
    ]

    by_author = [
        {"author": r["author"], "count": r["cnt"]}
        for r in conn.execute(
            "SELECT author, COUNT(*) as cnt FROM books GROUP BY author ORDER BY cnt DESC"
        )
    ]

    return {"total": total, "by_genre": by_genre, "by_author": by_author}

# ---------- ПОИСК ----------

def search(conn, query):
    """
    Поиск по автору, названию и жанру.
    Не чувствителен к регистру (включая кириллицу).
    Пустой запрос возвращает все книги.
    """
    if not query:
        return all_books(conn)

    books = all_books(conn)
    q = query.lower()
    return [
        b for b in books
        if q in (b["author"] or "").lower()
        or q in (b["title"] or "").lower()
        or q in (b["genre"] or "").lower()
    ]


