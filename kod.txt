import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
import sqlite3
import random
import string
from datetime import datetime

DB_NAME = 'Khasianov.db'

root = None
current_user = None


def calculate_age(birth_date_str):
    try:
        birth_date = datetime.strptime(birth_date_str, "%Y-%m-%d")
        today = datetime.today()
        return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    except:
        return 0

def validate_password(password):
    if len(password) < 6: return False
    if not any(char.isdigit() for char in password): return False
    if not any(char.isupper() for char in password): return False
    return True

def generate_key():
    chars = string.ascii_uppercase + string.digits
    return f"{''.join(random.choices(chars, k=4))}-{''.join(random.choices(chars, k=4))}-{''.join(random.choices(chars, k=4))}"

def clear_window():
    for widget in root.winfo_children():
        widget.destroy()


def show_auth_window():
    clear_window()
    tk.Label(root, text="Авторизация", font=("Arial", 20, "bold")).pack(pady=40)

    tk.Label(root, text="Почта или логин:").pack()
    email_entry = tk.Entry(root, width=35)
    email_entry.pack(pady=5)

    tk.Label(root, text="Пароль:").pack()
    pass_entry = tk.Entry(root, show="*", width=35)
    pass_entry.pack(pady=5)

    def login():
        global current_user
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM User WHERE email=? AND password=?", (email_entry.get(), pass_entry.get()))
        user = cursor.fetchone()
        conn.close()

        if user:
            current_user = {
                'id': user[0], 'email': user[1], 'password': user[2], 'balance': user[4],
                'age': calculate_age(user[3])
            }
            show_main_menu()
        else:
            messagebox.showerror("Ошибка", "Неверные данные")

    tk.Button(root, text="Войти", command=login, width=20, bg="#4CAF50", fg="white").pack(pady=10)
    tk.Button(root, text="Регистрация", command=show_reg_window, width=20).pack()
    tk.Button(root, text="Выход", command=root.quit).pack(pady=20)

def show_reg_window():
    clear_window()
    tk.Label(root, text="Регистрация", font=("Arial", 18)).pack(pady=20)
    tk.Label(root, text="Почта или логин:").pack()
    e_entry = tk.Entry(root, width=35); e_entry.pack()
    tk.Label(root, text="Пароль(>=6 симв., заглавная и цифра):").pack()
    p_entry = tk.Entry(root, show="*", width=35); p_entry.pack()
    tk.Label(root, text="Дата рождения (ГГГГ-ММ-ДД):").pack()
    b_entry = tk.Entry(root, width=35); b_entry.pack()

    def register():
        email = e_entry.get()
        password = p_entry.get()
        bd = b_entry.get()

        if not validate_password(password):
            return messagebox.showwarning("Ввод", "Пароль слишком простой")

        try:
          parts = bd.split("-")
          if len(parts) != 3:
              raise ValueError
        
          year = int(parts[0])
          month = int(parts[1])
          day = int(parts[2])

          current_year = datetime.today().year
          if not (1900 <= year <= current_year):
              return messagebox.showwarning("Ввод", f"Год должен быть от 1900!")

          if not (1 <= month <= 12):
              return messagebox.showwarning("Ввод", "Месяц должен быть от 01 до 12!")

          if not (1 <= day <= 31):
              return messagebox.showwarning("Ввод", "День должен быть от 01 до 31!")
          datetime(year, month, day)

        except ValueError:
            return messagebox.showwarning("Ввод", "Неверный формат даты! Используйте ГГГГ-ММ-ДД\nПример: 2000-01-25")

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO User (email, password, date_birthday, balance) VALUES (?, ?, ?, 0)",
                       (email, password, bd))
            conn.commit()
            messagebox.showinfo("Успех", "Аккаунт создан!")
            show_auth_window()
        except sqlite3.IntegrityError:
            messagebox.showerror("Ошибка", "Этот логин/почта уже заняты!")
        finally:
            conn.close()

    tk.Button(root, text="Создать", command=register, bg="#2196F3", fg="white").pack(pady=15)
    tk.Button(root, text="Назад", command=show_auth_window).pack()

def show_main_menu():
    clear_window()
    tk.Label(root, text="ГЛАВНОЕ ОКНО", font=("Arial", 22, "bold")).pack(pady=30)
    for text, cmd in [("Профиль", show_profile), ("Игры", show_games), ("Сообщения", show_messages), ("Выход", show_auth_window)]:
        tk.Button(root, text=text, command=cmd, width=35, height=2).pack(pady=5)

def show_profile():
    clear_window()
    conn = sqlite3.connect(DB_NAME)
    res = conn.execute("SELECT balance, date_birthday FROM User WHERE user_id=?", (current_user['id'],)).fetchone()
    current_user['balance'] = res[0]
    current_user['age'] = calculate_age(res[1])
    conn.close()

    tk.Label(root, text="Профиль", font=("Arial", 16, "bold")).pack(pady=20)
    tk.Label(root, text=f"Логин: {current_user['email']}").pack()
    tk.Label(root, text=f"Возраст: {current_user['age']}").pack()
    tk.Label(root, text=f"Баланс: {current_user['balance']} руб.", fg="blue", font=("Arial", 12, "bold")).pack(pady=10)

    def deposit():
        amount = simpledialog.askinteger("Пополнение", "Введите сумму:", parent=root, minvalue=1, maxvalue=1000000)
        if amount:
            conn = sqlite3.connect(DB_NAME)
            conn.execute("UPDATE User SET balance = balance + ? WHERE user_id=?", (amount, current_user['id']))
            conn.commit(); conn.close()
            messagebox.showinfo("Успех", f"Вы пополнили баланс на {amount} руб.")
            show_profile()

    tk.Button(root, text="Пополнить баланс", command=deposit, bg="orange").pack(pady=5)
    tk.Button(root, text="Назад", command=show_main_menu).pack(pady=10)

def show_games(category_id=None):
    clear_window()
    tk.Label(root, text="КАТАЛОГ", font=("Arial", 16, "bold")).pack(pady=5)
    filter_frame = tk.Frame(root); filter_frame.pack(fill="x", padx=10)
    tk.Button(filter_frame, text="Все", command=lambda: show_games(None)).pack(side="left", padx=2)

    conn = sqlite3.connect(DB_NAME); cursor = conn.cursor()
    cursor.execute("SELECT category_id, name FROM Category")
    for cat_id, cat_name in cursor.fetchall():
        tk.Button(filter_frame, text=cat_name, command=lambda c=cat_id: show_games(c)).pack(side="left", padx=2)

    container = tk.Frame(root); container.pack(fill="both", expand=True)
    canvas = tk.Canvas(container); scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scroll_frame = tk.Frame(canvas)
    scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    base_query = """
        SELECT g.game_id, g.name, g.price, d.name, g.sales_count, g.age_limit, g.id_developer, g.discount, g.date_added, d.country,
        (SELECT GROUP_CONCAT(Genre.name, ', ') FROM Genres_game JOIN Genre ON Genres_game.genre_id = Genre.genre_id WHERE Genres_game.game_id = g.game_id)
        FROM Game g JOIN Developer d ON g.id_developer = d.developer_id
    """
    if category_id:
        query = base_query + " JOIN Categories_game cg ON g.game_id = cg.game_id WHERE cg.category_id = ?"
        cursor.execute(query, (category_id,))
    else:
        cursor.execute(base_query)
    
    games = cursor.fetchall()
    for g in games:
        if current_user['age'] < g[5]: continue
        
        final_price = int(g[2] * (1 - g[7] / 100))
        f = tk.Frame(scroll_frame, bd=1, relief="ridge", pady=10); f.pack(fill="x", padx=10, pady=2)
        tk.Label(f, text=g[1], font=("Arial", 11, "bold")).pack(side="left", padx=5)
        
        if g[7] > 0:
            p_text = f"{g[2]} -> {final_price} р. (-{g[7]}%)"
            tk.Label(f, text=p_text, fg="red", font=("Arial", 10)).pack(side="left")
        else:
            tk.Label(f, text=f"{g[2]} р.", font=("Arial", 10)).pack(side="left")

        tk.Button(f, text="Купить", bg="green", fg="white", command=lambda data=g: show_game_details(data)).pack(side="right", padx=5)

    canvas.pack(side="left", fill="both", expand=True); scrollbar.pack(side="right", fill="y")
    tk.Button(root, text="Назад", command=show_main_menu).pack(pady=5); conn.close()

def show_game_details(data):
    g_id, name, price, d_name, sales, age, dev_id, discount, date, country, genres = data
    final_price = int(price * (1 - discount / 100))

    win = tk.Toplevel(root); win.geometry("400x450"); win.grab_set()
    tk.Label(win, text=name, font=("Arial", 16, "bold"), wraplength=350).pack(pady=15)

    age_display = f"{age}+"
    
    info = f"Разработчик: {d_name}\nСтрана: {country}\nЖанры: {genres}\nДата выхода: {date}\nВозрастной рейтинг: {age_display}\nКуплено раз: {sales}"
    tk.Label(win, text=info, justify="left", font=("Arial", 10)).pack(padx=20)
    
    if discount > 0: tk.Label(win, text=f"Старая цена: {price} р.", fg="red", font=("Arial", 10, "overstrike")).pack(pady=5)
    tk.Label(win, text=f"ЦЕНА: {final_price} руб.", font=("Arial", 14, "bold")).pack(pady=10)

    def confirm():
        conn_check = sqlite3.connect(DB_NAME)
        real_balance = conn_check.execute("SELECT balance FROM User WHERE user_id=?", 
                                          (current_user['id'],)).fetchone()[0]
        conn_check.close()

        if real_balance < final_price:
            return messagebox.showerror("Ошибка", f"Недостаточно средств! Баланс: {real_balance} р.")
        
        db = sqlite3.connect(DB_NAME)
        cur = db.cursor()
        try:
            key = generate_key()
            current_date = datetime.now().strftime("%Y-%m-%d %H:%M")

            cur.execute("UPDATE User SET balance = balance - ? WHERE user_id=?", (final_price, current_user['id']))
            cur.execute("UPDATE Game SET sales_count = sales_count + 1 WHERE game_id=?", (g_id,))
            
            cur.execute("""
                INSERT INTO Purchase (user_id, game_id, activation_key, purchased_date) 
                VALUES (?, ?, ?, ?)
            """, (current_user['id'], g_id, key, current_date))

            cur.execute("SELECT chat_id FROM Chat WHERE user_id=? AND developer_id=?", (current_user['id'], dev_id))
            res = cur.fetchone()
            chat_id = res[0] if res else None
            
            if not chat_id:
                cur.execute("INSERT INTO Chat (user_id, developer_id) VALUES (?, ?)", (current_user['id'], dev_id))
                chat_id = cur.lastrowid
            
            cur.execute("INSERT INTO Message (chat_id, content, date) VALUES (?, ?, ?)",
                        (chat_id, f"Ваш ключ для {name}: {key}", current_date))
            
            db.commit()
            
            current_user['balance'] = real_balance - final_price
            
            messagebox.showinfo("Успех", f"Игра {name} куплена!\nКлюч отправлен в личные сообщения.")
            win.destroy()
            show_games()
            
        except Exception as e:
            db.rollback()
            messagebox.showerror("Ошибка БД", f"Не удалось совершить покупку: {e}")
        finally:
            db.close()

    tk.Button(win, text="КУПИТЬ", bg="green", fg="white", font=("Arial", 12, "bold"), command=confirm).pack(pady=20)

def show_messages():
    clear_window()
    tk.Label(root, text="ВАШИ КЛЮЧИ", font=("Arial", 16, "bold")).pack(pady=10)
    conn = sqlite3.connect(DB_NAME)
    query = "SELECT d.name, m.content, m.date FROM Message m JOIN Chat c ON m.chat_id = c.chat_id JOIN Developer d ON c.developer_id = d.developer_id WHERE c.user_id = ? ORDER BY m.message_id DESC"
    msgs = conn.execute(query, (current_user['id'],)).fetchall(); conn.close()

    for dev, txt, dt in msgs:
        f = tk.Frame(root, relief="ridge", bd=1); f.pack(fill="x", padx=10, pady=2)
        tk.Label(f, text=f"От: {dev}", fg="darkgreen", font=("Arial", 9, "bold")).pack(anchor="w", padx=5)
        tk.Label(f, text=txt, font=("Courier", 10)).pack(anchor="w", padx=5)
        tk.Label(f, text=dt, font=("Arial", 7), fg="gray").pack(anchor="e", padx=5)

    tk.Button(root, text="Назад", command=show_main_menu).pack(pady=10)

if __name__ == "__main__":
    root = tk.Tk(); root.title("Khasianov Key Store"); root.geometry("800x700")
    show_auth_window(); root.mainloop()