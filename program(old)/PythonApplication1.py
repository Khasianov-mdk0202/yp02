import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
import sqlite3
import random
import string
from datetime import datetime

DB_NAME = 'Khasianov.db'


def calculate_age(birth_date_str):
    try:
        birth_date = datetime.strptime(birth_date_str, "%Y-%m-%d")
        today = datetime.today()
        return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    except:
        return 0


def validate_password(password):
    if len(password) < 6:
        return False
    if not any(char.isdigit() for char in password):
        return False
    if not any(char.isupper() for char in password):
        return False
    return True


def generate_key():
    chars = string.ascii_uppercase + string.digits
    return f"{''.join(random.choices(chars, k=4))}-{''.join(random.choices(chars, k=4))}-{''.join(random.choices(chars, k=4))}"


class GameStoreApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Khasianov Key Store")
        self.geometry("800x700")
        self.current_user = None
        self.show_auth_window()

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    # авторизация
    def show_auth_window(self):
        self.clear_window()
        tk.Label(self, text="Авторизация", font=("Arial", 20, "bold")).pack(pady=40)

        tk.Label(self, text="Почта или логин:").pack()
        email_entry = tk.Entry(self, width=35)
        email_entry.pack(pady=5)

        tk.Label(self, text="Пароль:").pack()
        pass_entry = tk.Entry(self, show="*", width=35)
        pass_entry.pack(pady=5)

        def login():
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM User WHERE email=? AND password=?", (email_entry.get(), pass_entry.get()))
            user = cursor.fetchone()
            conn.close()

            if user:
                self.current_user = {
                    'id': user[0], 'email': user[1], 'password': user[2], 'balance': user[4],
                    'age': calculate_age(user[3])
                }
                self.show_main_menu()
            else:
                messagebox.showerror("Ошибка", "Такого пользователя не существует или неверный пароль")

        tk.Button(self, text="Войти", command=login, width=20, bg="#4CAF50", fg="white").pack(pady=10)
        tk.Button(self, text="Регистрация", command=self.show_reg_window, width=20).pack()
        tk.Button(self, text="Выход", command=self.quit).pack(pady=20)

    # регистрация
    def show_reg_window(self):
        self.clear_window()
        tk.Label(self, text="Новый пользователь", font=("Arial", 18)).pack(pady=20)

        tk.Label(self, text="Почта или логин:").pack()
        e_entry = tk.Entry(self, width=35)
        e_entry.pack()

        tk.Label(self, text="Пароль (6+ символов, цифра, заглавная):").pack()
        p_entry = tk.Entry(self, show="*", width=35)
        p_entry.pack()

        tk.Label(self, text="Дата рождения (ГГГГ-ММ-ДД):").pack()
        b_entry = tk.Entry(self, width=35)

        b_entry.pack()

        def register():
            email, password, bd = e_entry.get(), p_entry.get(), b_entry.get()
            if not validate_password(password):
                return messagebox.showwarning("Ввод", "Слишком простой пароль")
            if datetime.today().year - datetime.strptime(bd, "%Y-%m-%d").year > 150:
                return messagebox.showwarning("Ввод", "Тебе не может быть столько лет!🤬🤬🤬🤬")

            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            try:
                cursor.execute("INSERT INTO User (email, password, date_birthday, balance) VALUES (?, ?, ?, 0)",
                               (email, password, bd))
                conn.commit()
                messagebox.showinfo("Успех", "Аккаунт создан!")
                self.show_auth_window()
            except sqlite3.IntegrityError:
                messagebox.showerror("Ошибка", "Этот email уже зарегистрирован!")
            finally:
                conn.close()

        tk.Button(self, text="Зарегистрироваться", command=register, bg="#2196F3", fg="white").pack(pady=15)
        tk.Button(self, text="Назад", command=self.show_auth_window).pack()

    def show_main_menu(self):
        self.clear_window()
        tk.Label(self, text="ГЛАВНОЕ ОКНО", font=("Arial", 22, "bold")).pack(pady=30)

        btns = [
            ("Профиль", self.show_profile),
            ("Игры", self.show_games),
            ("Личные сообщения", self.show_messages),
            ("Выход", self.show_auth_window)
        ]

        for text, cmd in btns:
            tk.Button(self, text=text, command=cmd, width=35, height=2).pack(pady=5)

    def show_profile(self):
        self.clear_window()
        conn = sqlite3.connect(DB_NAME)
        res = conn.execute("SELECT balance FROM User WHERE user_id=?", (self.current_user['id'],)).fetchone()
        self.current_user['balance'] = res[0]
        conn.close()

        tk.Label(self, text="Данные профиля", font=("Arial", 16, "bold")).pack(pady=20)
        tk.Label(self, text=f"Почта(Логин): {self.current_user['email']}", font=("Arial", 11)).pack()
        tk.Label(self, text=f"Возраст: {self.current_user['age']}", font=("Arial", 11)).pack()
        tk.Label(self, text=f"Баланс: {self.current_user['balance']} руб.", font=("Arial", 12, "bold"), fg="blue").pack(
            pady=10)

        def deposit():
            amount = simpledialog.askinteger("Пополнение", "Введите сумму пополнения (руб):",
                                             parent=self, minvalue=1, maxvalue=100000)

            if amount:
                conn = sqlite3.connect(DB_NAME)
                try:
                    conn.execute("UPDATE User SET balance = balance + ? WHERE user_id=?",
                                 (amount, self.current_user['id']))
                    conn.commit()
                    messagebox.showinfo("Успех", f"Баланс пополнен на {amount} руб.")
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Не удалось пополнить: {e}")
                finally:
                    conn.close()

                self.show_profile()

        tk.Button(self, text="Пополнить баланс", command=deposit, bg="orange").pack(pady=5)
        tk.Button(self, text="Назад", command=self.show_main_menu).pack(pady=15)

    # каталог игр
    def show_games(self, category_id=None):
        self.clear_window()
        tk.Label(self, text="КАТАЛОГ ИГР", font=("Arial", 16, "bold")).pack(pady=5)

        filter_frame = tk.Frame(self)
        filter_frame.pack(fill="x", padx=10, pady=5)

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        tk.Button(filter_frame, text="Все",
                  command=lambda: self.show_games(None)).pack(side="left", padx=2)

        cursor.execute("SELECT category_id, name FROM Category")
        categories = cursor.fetchall()

        for cat_id, cat_name in categories:
            tk.Button(filter_frame, text=cat_name,
                      command=lambda c=cat_id: self.show_games(c)).pack(side="left", padx=2)

        container = tk.Frame(self)
        container.pack(fill="both", expand=True)
        canvas = tk.Canvas(container)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas)
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        if category_id is None:
            query = """
                SELECT g.game_id, g.name, g.price, d.name, g.sales_count, g.age_limit, 
                       g.id_developer, g.discount, g.date_added, d.country,
                       (SELECT GROUP_CONCAT(Genre.name, ', ') 
                        FROM Genres_game JOIN Genre ON Genres_game.genre_id = Genre.genre_id 
                        WHERE Genres_game.game_id = g.game_id) as genres
                FROM Game g
                JOIN Developer d ON g.id_developer = d.developer_id
            """
            params = ()
        else:
            query = """
                SELECT g.game_id, g.name, g.price, d.name, g.sales_count, g.age_limit, 
                       g.id_developer, g.discount, g.date_added, d.country,
                       (SELECT GROUP_CONCAT(Genre.name, ', ') 
                        FROM Genres_game JOIN Genre ON Genres_game.genre_id = Genre.genre_id 
                        WHERE Genres_game.game_id = g.game_id) as genres
                FROM Game g
                JOIN Developer d ON g.id_developer = d.developer_id
                JOIN Categories_game cg ON g.game_id = cg.game_id
                WHERE cg.category_id = ?
            """
            params = (category_id,)

        if self.current_user['age'] < 18:
            if "WHERE" in query:
                query += " AND g.age_limit < 18"
            else:
                query += " WHERE g.age_limit < 18"

        cursor.execute(query, params)
        games = cursor.fetchall()

        # создание мини-окна
        for g in games:
            g_id, name, price, d_name, sales, age, dev_id, discount, date, country, genres = g
            final_price = int(price * (1 - discount / 100))

            f = tk.Frame(scroll_frame, bd=2, relief="ridge", pady=10, padx=10)
            f.pack(fill="x", padx=15, pady=5)

            tk.Label(f, text=name, font=("Arial", 11, "bold")).pack(side="left")
            tk.Label(f, text=f"({genres if genres else '...'})", fg="gray", font=("Arial", 8)).pack(side="left", padx=5)

            p_text = f"{final_price} р." if discount == 0 else f"{final_price} р. (-{discount}%)"
            tk.Label(f, text=p_text, font=("Arial", 10, "bold"), fg="blue").pack(side="left", padx=10)

            tk.Button(f, text="Купить", bg="green", fg="white",
                      command=lambda data=g: self.show_game_details(data)).pack(side="right")

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        tk.Button(self, text="Назад", command=self.show_main_menu).pack(pady=10)
        conn.close()

    # мини-окно с информацией об игре
    def show_game_details(self, data):
        g_id, name, price, d_name, sales, age, dev_id, discount, date, country, genres = data
        final_price = int(price * (1 - discount / 100))

        detail_win = tk.Toplevel(self)
        detail_win.title(f"Купить {name}")
        detail_win.geometry("400x350")
        detail_win.grab_set()

        tk.Label(detail_win, text=name, font=("Arial", 18, "bold"), wraplength=350).pack(pady=15)

        info_frame = tk.Frame(detail_win)
        info_frame.pack(fill="x", padx=30)

        details = [
            ("Разработчик:", d_name),
            ("Страна:", country),
            ("Жанры:", genres if genres else "Не указаны"),
            ("Дата выхода:", date),
            ("Возрастной рейтинг:", f"{age}+"),
            ("Куплено раз:", sales)
        ]

        for label, val in details:
            row = tk.Frame(info_frame)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=label, font=("Arial", 10, "bold")).pack(side="left")
            tk.Label(row, text=val, font=("Arial", 10)).pack(side="right")

        if discount > 0:
            tk.Label(detail_win, text=f"Старая цена: {price} руб.", font=("Arial", 10, "overstrike"), fg="red").pack()

        tk.Label(detail_win, text=f"Цена: {final_price} руб.", font=("Arial", 14, "bold")).pack(pady=5)

        def confirm_purchase():
            if self.current_user['balance'] < final_price:
                messagebox.showerror("Ошибка", "Недостаточно средств!")
                return

            db = sqlite3.connect(DB_NAME)
            cur = db.cursor()
            try:
                cur.execute("UPDATE User SET balance = balance - ? WHERE user_id=?",
                            (final_price, self.current_user['id']))
                cur.execute("UPDATE Game SET sales_count = sales_count + 1 WHERE game_id=?", (g_id,))

                cur.execute("SELECT chat_id FROM Chat WHERE user_id=? AND developer_id=?",
                            (self.current_user['id'], dev_id))
                res = cur.fetchone()
                chat_id = res[0] if res else None
                if not chat_id:
                    cur.execute("INSERT INTO Chat (user_id, developer_id) VALUES (?, ?)",
                                (self.current_user['id'], dev_id))
                    chat_id = cur.lastrowid

                key = generate_key()
                cur.execute("INSERT INTO Message (chat_id, content, date) VALUES (?, ?, ?)",
                            (chat_id, f"Ваш ключ для {name}: {key}", datetime.now().strftime("%Y-%m-%d %H:%M")))

                db.commit()
                messagebox.showinfo("Успех", f"Игра {name} успешно куплена!")
                detail_win.destroy()
                self.show_games()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))
            finally:
                db.close()

        tk.Button(detail_win, text="КУПИТЬ", bg="green", fg="white",
                  font=("Arial", 12, "bold"), pady=10, command=confirm_purchase).pack(pady=20)

    # личные сообщения
    def show_messages(self):
        self.clear_window()
        tk.Label(self, text="ВАШИ КЛЮЧИ", font=("Arial", 16, "bold")).pack(pady=15)

        conn = sqlite3.connect(DB_NAME)
        query = """
            SELECT d.name, m.content, m.date 
            FROM Message m
            JOIN Chat c ON m.chat_id = c.chat_id
            JOIN Developer d ON c.developer_id = d.developer_id
            WHERE c.user_id = ?
            ORDER BY m.message_id DESC
        """
        msgs = conn.execute(query, (self.current_user['id'],)).fetchall()
        conn.close()

        if not msgs:
            tk.Label(self, text="Сообщений пока нет.").pack(pady=20)

        for dev_name, content, date in msgs:
            box = tk.Frame(self, relief="groove", borderwidth=1, pady=5)
            box.pack(fill="x", padx=20, pady=2)
            tk.Label(box, text=f"От: {dev_name}", fg="darkgreen", font=("Arial", 9, "bold")).pack(anchor="w", padx=5)
            tk.Label(box, text=content, font=("Courier", 10)).pack(anchor="w", padx=5)
            tk.Label(box, text=date, font=("Arial", 7), fg="gray").pack(anchor="e", padx=5)

        tk.Button(self, text="Назад", command=self.show_main_menu).pack(pady=20)


if __name__ == "__main__":
    app = GameStoreApp()
    app.mainloop()
