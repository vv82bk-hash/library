"""
Графический интерфейс домашней библиотеки.
Возможности: добавление/редактирование/удаление книг,
живой поиск, статистика, генерация отчёта.
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import database as db
from report_generator import generate_report

# Цветовая схема
C = {
    "bg":            "#f0f2f5",
    "surface":       "#ffffff",
    "header":        "#1a1a2e",
    "primary":       "#4a6cf7",
    "success":       "#10b981",
    "warning":       "#f59e0b",
    "danger":        "#ef4444",
    "text":          "#1e293b",
    "text_light":    "#64748b",
    "border":        "#e2e8f0",
    "input_bg":      "#f8fafc",
    "hover":         "#f1f5f9",
    "stripe_1":      "#ffffff",
    "stripe_2":      "#f8fafc",
    "selected":      "#e0e7ff",
}

FONT = "Segoe UI"


class App:
    """Главный класс приложения."""

    def __init__(self, root):
        self.root = root
        self.root.title("Домашняя библиотека")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 550)
        self.root.configure(bg=C["bg"])

        # База данных
        self.conn = db.connect()
        db.init(self.conn)

        # Переменные формы
        self.var_author = tk.StringVar()
        self.var_title = tk.StringVar()
        self.var_year = tk.StringVar()
        self.var_genre = tk.StringVar()
        self.var_search = tk.StringVar()
        self.selected_id = None

        # Построение интерфейса
        self._setup_styles()
        self._build_ui()
        self._load_all_books()

    # ---------- СТИЛИ ----------
    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=C["surface"],
                        foreground=C["text"], fieldbackground=C["surface"],
                        rowheight=44, font=(FONT, 12), borderwidth=0)
        style.configure("Treeview.Heading", background=C["surface"],
                        foreground=C["text_light"], font=(FONT, 11, "bold"),
                        padding=(14, 10), borderwidth=0, relief="flat")
        style.map("Treeview", background=[("selected", C["selected"])],
                  foreground=[("selected", C["text"])])

    # ---------- ПОСТРОЕНИЕ UI ----------
    def _build_ui(self):
        self._build_header()
        body = tk.Frame(self.root, bg=C["bg"])
        body.pack(fill=tk.BOTH, expand=True)
        self._build_left_panel(body)
        self._build_right_panel(body)

    def _build_header(self):
        h = tk.Frame(self.root, bg=C["header"], height=56)
        h.pack(fill=tk.X); h.pack_propagate(False)
        tk.Label(h, text="📚  Домашняя библиотека", font=(FONT, 18, "bold"),
                 bg=C["header"], fg="white").pack(side=tk.LEFT, padx=20, pady=12)
        self.lbl_count = tk.Label(h, text="", font=(FONT, 12),
                                  bg=C["header"], fg="#94a3b8")
        self.lbl_count.pack(side=tk.RIGHT, padx=20, pady=12)

    def _build_left_panel(self, body):
        """Левая панель с канвасом и скроллбаром."""
        container = tk.Frame(body, bg=C["surface"], width=340,
                             highlightbackground=C["border"], highlightthickness=1)
        container.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 2))
        container.pack_propagate(False)

        canvas = tk.Canvas(container, bg=C["surface"], highlightthickness=0, width=338)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        left = tk.Frame(canvas, bg=C["surface"])

        left.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=left, anchor="nw", width=338)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

        self._build_search(left)
        self._build_form(left)
        self._build_actions(left)

    def _build_search(self, parent):
        c = tk.Frame(parent, bg=C["surface"])
        c.pack(fill=tk.X, padx=16, pady=(16, 8))
        tk.Label(c, text="🔍  Поиск", font=(FONT, 13, "bold"),
                 bg=C["surface"], fg=C["text"]).pack(anchor="w", pady=(0, 6))

        inp = tk.Frame(c, bg=C["surface"], highlightbackground=C["border"], highlightthickness=1)
        inp.pack(fill=tk.X)
        self.search_entry = tk.Entry(inp, textvariable=self.var_search,
                                     font=(FONT, 12), bg=C["input_bg"], fg=C["text"],
                                     relief="flat", borderwidth=0, insertbackground=C["primary"])
        self.search_entry.pack(fill=tk.X, ipady=6, padx=10, pady=6)
        self.search_entry.bind("<KeyRelease>", self._on_search)

        tk.Label(c, text="По автору, названию или жанру", font=(FONT, 9),
                 bg=C["surface"], fg=C["text_light"]).pack(anchor="w", pady=(3, 0))
        ttk.Separator(parent, orient="horizontal").pack(fill=tk.X, padx=16, pady=10)

    def _build_form(self, parent):
        c = tk.Frame(parent, bg=C["surface"])
        c.pack(fill=tk.X, padx=16, pady=8)
        tk.Label(c, text="📝  Данные книги", font=(FONT, 13, "bold"),
                 bg=C["surface"], fg=C["text"]).pack(anchor="w", pady=(0, 10))

        for label, var in [
            ("Автор", self.var_author), ("Название", self.var_title),
            ("Год издания", self.var_year), ("Жанр", self.var_genre),
        ]:
            f = tk.Frame(c, bg=C["surface"]); f.pack(fill=tk.X, pady=4)
            tk.Label(f, text=label, font=(FONT, 11), bg=C["surface"],
                     fg=C["text_light"]).pack(anchor="w", pady=(0, 3))
            ef = tk.Frame(f, bg=C["surface"], highlightbackground=C["border"], highlightthickness=1)
            ef.pack(fill=tk.X)
            tk.Entry(ef, textvariable=var, font=(FONT, 12), bg=C["input_bg"],
                     fg=C["text"], relief="flat", borderwidth=0,
                     insertbackground=C["primary"]).pack(fill=tk.X, ipady=5, padx=10, pady=2)

        bc = tk.Frame(c, bg=C["surface"]); bc.pack(fill=tk.X, pady=(14, 0))
        r1 = tk.Frame(bc, bg=C["surface"]); r1.pack(fill=tk.X)
        for text, color, cmd in [
            ("➕  Добавить", C["success"], self._add_book),
            ("✏️  Изменить", C["primary"], self._update_book),
        ]:
            tk.Button(r1, text=text, bg=color, fg="white", font=(FONT, 11, "bold"),
                      relief="flat", borderwidth=0, padx=10, pady=7, cursor="hand2",
                      command=cmd).pack(side=tk.LEFT, padx=3, fill=tk.X, expand=True)

        r2 = tk.Frame(bc, bg=C["surface"]); r2.pack(fill=tk.X, pady=(6, 0))
        tk.Button(r2, text="🗑  Удалить", bg=C["danger"], fg="white",
                  font=(FONT, 11, "bold"), relief="flat", borderwidth=0,
                  padx=10, pady=7, cursor="hand2",
                  command=self._delete_book).pack(fill=tk.X, expand=True)

        tk.Button(c, text="Очистить поля", bg=C["surface"], fg=C["text_light"],
                  font=(FONT, 11), relief="flat", borderwidth=0, padx=6, pady=5,
                  cursor="hand2", activebackground=C["hover"],
                  command=self._clear_form).pack(pady=(12, 0))
        ttk.Separator(parent, orient="horizontal").pack(fill=tk.X, padx=16, pady=10)

    def _build_actions(self, parent):
        c = tk.Frame(parent, bg=C["surface"])
        c.pack(fill=tk.X, padx=16, pady=10)
        for text, color, cmd in [
            ("📊  Статистика", C["warning"], self._show_stats),
            ("📄  Отчёт", "#8b5cf6", self._show_report),
        ]:
            tk.Button(c, text=text, bg=color, fg="white", font=(FONT, 12, "bold"),
                      relief="flat", borderwidth=0, padx=10, pady=10, cursor="hand2",
                      command=cmd).pack(fill=tk.X, pady=3)

    def _build_right_panel(self, body):
        right = tk.Frame(body, bg=C["surface"])
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2)

        tf = tk.Frame(right, bg=C["surface"]); tf.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        self.tree = ttk.Treeview(tf, columns=("№", "Автор", "Название", "Год", "Жанр"),
                                 show="headings", selectmode="browse")
        for col, w, anchor in [
            ("№", 40, "center"), ("Автор", 190, "w"), ("Название", 270, "w"),
            ("Год", 55, "center"), ("Жанр", 130, "w"),
        ]:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor=anchor, stretch=(col not in ("№", "Год"))) # type: ignore

        vsb = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.tag_configure("even", background=C["stripe_1"])
        self.tree.tag_configure("odd", background=C["stripe_2"])
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        tk.Label(right, text="💡  Выберите книгу в таблице, чтобы изменить или удалить",
                 font=(FONT, 10), bg=C["surface"],
                 fg=C["text_light"]).pack(pady=(8, 12))

    # ---------- ЛОГИКА ----------
    def _load_all_books(self):
        self._update_table(db.all_books(self.conn))

    def _on_search(self, event=None):
        self._update_table(db.search(self.conn, self.var_search.get().strip()))

    def _update_table(self, books):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for i, b in enumerate(books):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end", values=(
                i + 1, b["author"], b["title"],
                b["year"] if b["year"] else "",
                b["genre"] if b["genre"] else "",
            ), tags=(b["id"], tag))
        self.lbl_count.config(text=f"📖  {len(books)} книг(и)")

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel: return
        v = self.tree.item(sel[0], "values")
        self.selected_id = self.tree.item(sel[0], "tags")[0]
        self.var_author.set(v[1]); self.var_title.set(v[2])
        self.var_year.set(v[3]); self.var_genre.set(v[4])

    def _clear_form(self):
        for var in (self.var_author, self.var_title, self.var_year, self.var_genre):
            var.set("")
        self.selected_id = None

    def _get_form_data(self):
        a = self.var_author.get().strip()
        t = self.var_title.get().strip()
        if not a or not t:
            messagebox.showerror("Ошибка", "Автор и название обязательны!")
            return None
        y = None
        if self.var_year.get().strip():
            try: y = int(self.var_year.get().strip())
            except ValueError:
                messagebox.showerror("Ошибка", "Год должен быть числом!"); return None
        return a, t, y, self.var_genre.get().strip()

    # ---------- КНОПКИ С ПОДТВЕРЖДЕНИЕМ ----------
    def _add_book(self):
        """Добавление с подтверждением."""
        data = self._get_form_data()
        if not data:
            return
        author, title, year, genre = data
        if messagebox.askyesno(
            "Подтверждение",
            f"Добавить книгу?\n\n"
            f"Автор: {author}\n"
            f"Название: {title}\n"
            f"Год: {year if year else '—'}\n"
            f"Жанр: {genre if genre else '—'}"
        ):
            db.add(self.conn, author, title, year, genre)
            self._clear_form()
            self._refresh()
            messagebox.showinfo("Готово", f"Книга «{title}» добавлена!")

    def _update_book(self):
        """Обновление с подтверждением."""
        if not self.selected_id:
            messagebox.showwarning("Внимание", "Выберите книгу для редактирования!")
            return
        data = self._get_form_data()
        if not data:
            return
        author, title, year, genre = data
        if messagebox.askyesno(
            "Подтверждение",
            f"Обновить книгу?\n\n"
            f"Автор: {author}\n"
            f"Название: {title}\n"
            f"Год: {year if year else '—'}\n"
            f"Жанр: {genre if genre else '—'}"
        ):
            db.update(self.conn, self.selected_id, author, title, year, genre)
            self._clear_form()
            self._refresh()
            messagebox.showinfo("Готово", f"Книга «{title}» обновлена!")

    def _delete_book(self):
        """Удаление с подтверждением."""
        if not self.selected_id:
            messagebox.showwarning("Внимание", "Выберите книгу для удаления!")
            return
        title = self.var_title.get().strip()
        author = self.var_author.get().strip()
        if messagebox.askyesno(
            "Подтверждение",
            f"Удалить книгу?\n\n"
            f"Автор: {author}\n"
            f"Название: {title}"
        ):
            db.delete(self.conn, self.selected_id)
            self._clear_form()
            self._refresh()
            messagebox.showinfo("Готово", f"Книга «{title}» удалена!")

    def _refresh(self):
        self._update_table(db.search(self.conn, self.var_search.get().strip()))

    # ---------- ОКНА ----------
    def _show_stats(self):
        """Открывает окно статистики."""
        s = db.stats(self.conn)
        win = tk.Toplevel(self.root)
        win.title("Статистика")
        win.geometry("600x540")
        win.configure(bg=C["surface"])
        win.transient(self.root)
        win.grab_set()

        # Заголовок
        tk.Label(win, text="📊  Статистика библиотеки",
                 font=(FONT, 17, "bold"),
                 bg=C["surface"], fg=C["text"]).pack(pady=(20, 6))

        # Всего книг
        tf = tk.Frame(win, bg=C["primary"])
        tf.pack(fill=tk.X, padx=20, pady=(10, 16))
        tk.Label(tf, text=f"📚  Всего книг:  {s['total']}",
                 font=(FONT, 15, "bold"),
                 bg=C["primary"], fg="white").pack(pady=14)

        # Колонки с жанрами и авторами
        cols = tk.Frame(win, bg=C["surface"])
        cols.pack(fill=tk.BOTH, expand=True, padx=20)

        for side, title, data, key in [
            (tk.LEFT, "🏷️  По жанрам", s["by_genre"], "genre"),
            (tk.LEFT, "👤  По авторам", s["by_author"], "author"),
        ]:
            f = tk.Frame(cols, bg=C["input_bg"],
                         highlightbackground=C["border"], highlightthickness=1)
            f.pack(side=side, fill=tk.BOTH, expand=True, padx=4) # type: ignore

            tk.Label(f, text=title, font=(FONT, 12, "bold"),
                     bg=C["input_bg"], fg=C["text"]).pack(anchor="w", padx=14, pady=(10, 6))

            t = tk.Text(f, height=12, width=28, font=(FONT, 11),
                        bg=C["input_bg"], fg=C["text"], relief="flat",
                        borderwidth=0, padx=14, pady=6)
            t.pack(fill=tk.BOTH, expand=True, padx=4, pady=(0, 8))
            for item in data:
                t.insert(tk.END, f"  •  {item[key]}  —  {item['count']} шт.\n")
            t.config(state="disabled")

        # Кнопка закрыть
        tk.Button(win, text="Закрыть", command=win.destroy,
                  bg=C["danger"], fg="white",
                  font=(FONT, 11, "bold"),
                  relief="flat", borderwidth=0,
                  padx=20, pady=8, cursor="hand2").pack(pady=16)

    def _show_report(self):
        """Открывает окно отчёта."""
        s = db.stats(self.conn)
        generate_report(s, "report.txt")

        with open("report.txt", encoding="utf-8") as f:
            content = f.read()

        win = tk.Toplevel(self.root)
        win.title("Отчёт")
        win.geometry("680x650")
        win.minsize(550, 450)
        win.configure(bg=C["surface"])
        win.transient(self.root)
        win.grab_set()

        # Заголовок
        tk.Label(win, text="📄  Отчёт о библиотеке",
                 font=(FONT, 17, "bold"),
                 bg=C["surface"], fg=C["text"]).pack(pady=(20, 10))

        # Текст отчёта
        txf = tk.Frame(win, bg=C["input_bg"],
                       highlightbackground=C["border"], highlightthickness=1)
        txf.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 12))

        rt = tk.Text(txf, font=("Consolas", 13), bg=C["input_bg"],
                     fg=C["text"], wrap=tk.WORD, relief="flat",
                     borderwidth=0, padx=18, pady=18)
        rt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        sb = ttk.Scrollbar(txf, orient="vertical", command=rt.yview)
        rt.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        rt.insert("1.0", content)
        rt.config(state="disabled")

        # Кнопки
        br = tk.Frame(win, bg=C["surface"])
        br.pack(pady=(0, 20))

        tk.Button(br, text="💾  Сохранить как...",
                  bg=C["success"], fg="white",
                  font=(FONT, 11, "bold"),
                  relief="flat", borderwidth=0,
                  padx=16, pady=8, cursor="hand2",
                  command=lambda: self._save_report(win)).pack(side=tk.LEFT, padx=4)

        tk.Button(br, text="Закрыть", command=win.destroy,
                  bg=C["danger"], fg="white",
                  font=(FONT, 11, "bold"),
                  relief="flat", borderwidth=0,
                  padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=4)

    def _save_report(self, parent):
        """Сохраняет отчёт в выбранное пользователем место."""
        filename = filedialog.asksaveasfilename(
            parent=parent, defaultextension=".txt",
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")],
            initialfile="report.txt")
        if filename:
            with open("report.txt", encoding="utf-8") as src:
                with open(filename, "w", encoding="utf-8") as dst:
                    dst.write(src.read())
            messagebox.showinfo("Готово", f"Отчёт сохранён:\n{filename}")


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()