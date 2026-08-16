def generate_report(stats: dict, filename: str = "report.txt") -> None:
    """
    Генерирует красиво оформленный txt-отчёт о домашней библиотеке.

    Аргументы:
        stats: словарь с ключами:
            - total (int): общее количество книг
            - by_genre (list[dict]): [{"genre": str, "count": int}, ...]
            - by_author (list[dict]): [{"author": str, "count": int}, ...]
        filename: имя выходного файла (по умолчанию "report.txt")
    """
    # ─── Вспомогательная функция для создания таблицы ───
    def make_table(title: str, column_name: str, data: list, key: str) -> list:
        """Создаёт строки таблицы с рамками."""
        result = []
        result.append(f"  {title}:")
        result.append("  ┌──────────────────────────────────────────┬───────────┐")
        result.append(f"  │ {column_name:<40} │  Кол-во   │")
        result.append("  ├──────────────────────────────────────────┼───────────┤")
        
        for item in data:
            value = (item[key] or "без названия")[:38]
            count = item["count"]
            result.append(f"  │ {value:<40} │ {count:>9} │")
        
        result.append("  └──────────────────────────────────────────┴───────────┘")
        result.append("")
        return result

    # ─── Сортировка данных ───
    genres = sorted(stats["by_genre"], key=lambda x: x["count"], reverse=True)
    authors = sorted(stats["by_author"], key=lambda x: x["count"], reverse=True)

    # ─── Формирование отчёта ───
    lines = []
    
    # Шапка
    lines.append("")
    lines.append("  ╔══════════════════════════════════════════════════════╗")
    lines.append("  ║          📚  ОТЧЁТ О ДОМАШНЕЙ БИБЛИОТЕКЕ            ║")
    lines.append("  ╚══════════════════════════════════════════════════════╝")
    lines.append("")
    lines.append(f"  📖  Всего книг: {stats['total']}")
    lines.append("")

    # Таблицы
    lines.extend(make_table("🏷️  Распределение по жанрам", "Жанр", genres, "genre"))
    lines.extend(make_table("👤  Распределение по авторам", "Автор", authors, "author"))

    # Итоги
    lines.append("  " + "─" * 56)
    if genres:
        lines.append(f"  💡  Самый популярный жанр: {genres[0]['genre']}")
    if authors:
        lines.append(f"  ⭐  Самый читаемый автор: {authors[0]['author']}")
    lines.append(f"  📊  Всего жанров: {len(genres)}")
    lines.append(f"  👥  Всего авторов: {len(authors)}")
    lines.append("")
    lines.append("  📅  Отчёт сгенерирован с помощью ИИ")
    lines.append("  " + "═" * 56)
    lines.append("")

    # ─── Сохранение в файл ───
    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))