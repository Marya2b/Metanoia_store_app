import tkinter as tk
from tkinter import messagebox, scrolledtext
import sqlite3
import hashlib
import datetime
from PIL import Image, ImageTk
import os
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from bidi.algorithm import get_display
import arabic_reshaper
import jdatetime

DB_PATH = "metanoia_store.db"
BG_COLOR = "#0f172a"
FONT = ("Vazirmatn", 12)
TEXT_COLOR = "white"
BUTTON_BG = "#2c3e50"
BUTTON_FG = "white"
MATPLOTLIB_PERSIAN_FONT = "Vazirmatn"


plt.rcParams['font.family'] = MATPLOTLIB_PERSIAN_FONT
plt.rcParams['font.size'] = 10
plt.rcParams['axes.unicode_minus'] = False


class MetanoiaStoreApp:
    def __init__(self, master):
        self.master = master
        master.title("فروشگاه متانویا")
        master.geometry("1000x700")
        master.configure(bg=BG_COLOR)

        self.current_user = None
        self.cart_items = {}

        self.init_db()
        self.create_main_screen_widgets()

    def init_db(self):
        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("DROP TABLE IF EXISTS cart")
            c.execute("DROP TABLE IF EXISTS orders")
            c.execute("DROP TABLE IF EXISTS products")
            c.execute("DROP TABLE IF EXISTS users")


            c.execute('''CREATE TABLE IF NOT EXISTS users (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                username TEXT UNIQUE,
                                password TEXT,
                                fname TEXT,
                                lname TEXT,
                                address TEXT,
                                age INTEGER,
                                is_admin INTEGER DEFAULT 0
                            )''')


            c.execute('''CREATE TABLE IF NOT EXISTS products (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                name TEXT UNIQUE,
                                category TEXT,
                                price REAL,
                                description TEXT,
                                stock INTEGER,
                                image_path TEXT
                            )''')

            c.execute('''CREATE TABLE IF NOT EXISTS orders (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                user_id INTEGER,
                                product_id INTEGER,
                                product_name TEXT,
                                quantity INTEGER,
                                total_price REAL,
                                order_date TEXT,
                                FOREIGN KEY (user_id) REFERENCES users(id),
                                FOREIGN KEY (product_id) REFERENCES products(id)
                            )''')


            c.execute('''CREATE TABLE IF NOT EXISTS cart (
                                user_id INTEGER,
                                product_id INTEGER,
                                quantity INTEGER,
                                PRIMARY KEY (user_id, product_id),
                                FOREIGN KEY (user_id) REFERENCES users(id),
                                FOREIGN KEY (product_id) REFERENCES products(id)
                            )''')
            conn.commit()

            admin_username = "admin"
            admin_password_hash = self.hash_password("13512571")
            c.execute("SELECT * FROM users WHERE username=?", (admin_username,))
            if not c.fetchone():
                c.execute(
                    "INSERT INTO users (username, password, fname, lname, address, age, is_admin) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (admin_username, admin_password_hash, "مدیر", "سیستم", "خیابان اصلی، کوچه مدیریت، پلاک 1", 35, 1))
                conn.commit()  # Commit admin user creation
                print("Admin user created.")


            user_username = "ali.ahmadi"
            user_password_hash = self.hash_password("userpass")
            c.execute("SELECT * FROM users WHERE username=?", (user_username,))
            if not c.fetchone():
                c.execute(
                    "INSERT INTO users (username, password, fname, lname, address, age, is_admin) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (user_username, user_password_hash, "علی", "احمدی", "خیابان فرعی، کوچه دانش، پلاک 10", 28, 0))
                conn.commit()  # Commit regular user creation
                print("Regular user created.")


            dummy_users = [
                ("sara.mohammadi", self.hash_password("sara123"), "سارا", "محمدی", "خیابان آزادی، پلاک 5", 25, 0),
                ("reza.amini", self.hash_password("reza456"), "رضا", "امینی", "بلوار کشاورز، کوچه 3", 30, 0)
            ]
            for username, password_hash, fname, lname, address, age, is_admin in dummy_users:
                c.execute("SELECT id FROM users WHERE username = ?", (username,))
                if not c.fetchone():
                    c.execute(
                        "INSERT INTO users (username, password, fname, lname, address, age, is_admin) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (username, password_hash, fname, lname, address, age, is_admin))
            conn.commit()
            print("Dummy users added.")


            sample_products = [
                ("لپ تاپ ایسوس مدل ZenBook", "لپ تاپ", 35000000, "پردازنده Core i7، رم 16GB، حافظه 512GB SSD", 15,
                 "images/zenbook.png"),
                ("لپ تاپ لنوو مدل IdeaPad", "لپ تاپ", 22000000, "پردازنده Core i5، رم 8GB، حافظه 256GB SSD", 20,
                 "images/IdeaPad.png"),
                ("کیبورد مکانیکی ریزر", "کیبورد", 3500000, "سوییچ‌های سبز، نورپردازی RGB", 50,
                 "images/razerkeyboard.png"),
                ("کیبورد بیسیم لاجیتک", "کیبورد", 1200000, "طراحی ارگونومیک، اتصال بلوتوث", 75,
                 "images/logitech.png"),
                ("موس گیمینگ لاجیتک G502", "موس", 2800000, "11 دکمه قابل برنامه‌ریزی، سنسور اپتیکال", 60,
                 "images/logimouse.png"),
                ("موس بیسیم مایکروسافت", "موس", 750000, "طراحی جمع‌وجور، عمر باتری طولانی", 100,
                 "images/micromouse.png"),
                ("کیس کامپیوتر گرین", "کیس کامپیوتر", 4800000, "فضای داخلی بزرگ، سیستم خنک‌کننده عالی", 10,
                 "images/greencase.png"),
                ("مداد دیجیتالی اپل", "مداد دیجیتالی", 8000000, "سازگار با آیپد، دقت بالا", 30,
                 "images/applepen.png"),
                ("هارد اکسترنال وسترن دیجیتال", "حافظه جانبی", 4000000, "1 ترابایت، USB 3.0", 40, "images/external.png"),
                ("هدست گیمینگ هایپرایکس", "هدست", 2500000, "صدای فراگیر 7.1، میکروفون نویزگیر", 30,
                 "images/hyperx.png")
            ]
            for prod_name, prod_cat, prod_price, prod_desc, prod_stock, img_path in sample_products:
                c.execute("SELECT id FROM products WHERE name = ?", (prod_name,))
                if not c.fetchone():
                    c.execute(
                        "INSERT INTO products (name, category, price, description, stock, image_path) VALUES (?, ?, ?, ?, ?, ?)",
                        (prod_name, prod_cat, prod_price, prod_desc, prod_stock, img_path))
            conn.commit()
            print("Sample products added.")

            c.execute("SELECT id FROM users WHERE username = 'ali.ahmadi'")
            ali_user_row = c.fetchone()
            ali_id = ali_user_row[0] if ali_user_row else None

            c.execute("SELECT id FROM users WHERE username = 'sara.mohammadi'")
            sara_user_row = c.fetchone()
            sara_id = sara_user_row[0] if sara_user_row else None


            c.execute("SELECT id, name, price FROM products WHERE name = 'کیس کامپیوتر گرین'")
            case_green_row = c.fetchone()
            case_green_id = case_green_row[0] if case_green_row else None
            case_green_name = case_green_row[1] if case_green_row else None
            case_green_price = case_green_row[2] if case_green_row else None

            c.execute("SELECT id, name, price FROM products WHERE name = 'هدست گیمینگ هایپرایکس'")
            headset_row = c.fetchone()
            headset_id = headset_row[0] if headset_row else None
            headset_name = headset_row[1] if headset_row else None
            headset_price = headset_row[2] if headset_row else None

            c.execute("SELECT id, name, price FROM products WHERE name = 'لپ تاپ ایسوس مدل ZenBook'")
            laptop_asus_row = c.fetchone()
            laptop_asus_id = laptop_asus_row[0] if laptop_asus_row else None
            laptop_asus_name = laptop_asus_row[1] if laptop_asus_row else None
            laptop_asus_price = laptop_asus_row[2] if laptop_asus_row else None

            if ali_id and case_green_id and headset_id and laptop_asus_id and sara_id:  # Ensure all required IDs are found
                dummy_orders = [
                    (ali_id, case_green_id, case_green_name, 2, case_green_price * 2, "2024-01-15 10:00:00"),
                    (ali_id, headset_id, headset_name, 1, headset_price * 1, "2024-02-20 11:30:00"),
                    (sara_id, laptop_asus_id, laptop_asus_name, 1, laptop_asus_price * 1, "2024-03-01 09:00:00"),
                    (ali_id, case_green_id, case_green_name, 1, case_green_price * 1, "2024-04-10 14:00:00")
                    # Another order for 'کیس کامپیوتر گرین'
                ]
                for user_id, prod_id, prod_name, qty, total_p, order_dt in dummy_orders:
                    c.execute(
                        "INSERT INTO orders (user_id, product_id, product_name, quantity, total_price, order_date) VALUES (?, ?, ?, ?, ?, ?)",
                        (user_id, prod_id, prod_name, qty, total_p, order_dt))
                conn.commit()
                print("Dummy orders added.")
            else:
                print("Warning: Not all dummy user/product IDs found for adding orders. Skipping dummy orders.")


            self.create_dummy_image_files()

        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در اولیه سازی پایگاه داده: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()

    def create_dummy_image_files(self):

        dummy_image_names = [
            "laptop_asus.png", "laptop_lenovo.png",
            "keyboard_razer.png", "keyboard_logitech.png",
            "mouse_g502.png", "mouse_microsoft.png",
            "case_green.png", "apple_pencil.png",
            "hdd_wd.png", "headset_hyperx.png"
        ]
        if not os.path.exists("images"):
            os.makedirs("images")
        for img_name in dummy_image_names:
            path = os.path.join("images", img_name)
            if not os.path.exists(path):
                # Create a small blank image
                img = Image.new('RGB', (100, 100), color='gray')
                img.save(path)
                print(f"Created dummy image: {path}")

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def clear_frame(self):
        for widget in self.master.winfo_children():
            widget.destroy()

    def create_main_screen_widgets(self):
        self.clear_frame()
        self.master.title("فروشگاه متانویا - صفحه اصلی")

        tk.Label(self.master, text="به فروشگاه متانویا خوش آمدید", bg=BG_COLOR, fg="gold",
                 font=("Vazirmatn", 24, "bold")).pack(pady=50)

        button_frame = tk.Frame(self.master, bg=BG_COLOR)
        button_frame.pack(pady=20)

        tk.Button(button_frame, text="ورود", command=self.show_login_screen, bg="lightgreen", fg="black",
                  font=("Vazirmatn", 16), width=20, height=2).grid(row=0, column=0, padx=20)
        tk.Button(button_frame, text="ثبت‌نام", command=self.show_register_screen, bg=BUTTON_BG, fg=BUTTON_FG,
                  font=("Vazirmatn", 16), width=20, height=2).grid(row=0, column=1, padx=20)

    def show_login_screen(self):
        self.clear_frame()
        self.master.title("ورود به حساب کاربری")

        tk.Label(self.master, text="ورود به حساب کاربری", bg=BG_COLOR, fg="gold", font=("Vazirmatn", 20, "bold")).pack(
            pady=30)

        login_frame = tk.Frame(self.master, bg=BG_COLOR)
        login_frame.pack(pady=20)

        tk.Label(login_frame, text="نام کاربری:", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT).grid(row=0, column=0, padx=5,
                                                                                              pady=10, sticky="e")
        self.username_entry = tk.Entry(login_frame, font=FONT)
        self.username_entry.grid(row=0, column=1, padx=5, pady=10)


        tk.Label(login_frame, text="رمز عبور:", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT).grid(row=1, column=0, padx=5,
                                                                                            pady=10, sticky="e")
        self.password_entry = tk.Entry(login_frame, show="*", font=FONT)
        self.password_entry.grid(row=1, column=1, padx=5, pady=10)


        tk.Button(login_frame, text="ورود", command=self.login, bg="lightgreen", fg="black", font=FONT, width=20).grid(
            row=2, column=0, columnspan=2, pady=15)
        tk.Button(login_frame, text="بازگشت به صفحه اصلی", command=self.create_main_screen_widgets, bg=BUTTON_BG,
                  fg=BUTTON_FG, font=FONT, width=20).grid(row=3, column=0, columnspan=2, pady=5)

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        hashed_password = self.hash_password(password)

        if not username or not password:
            messagebox.showerror("خطا", "لطفاً نام کاربری و رمز عبور را وارد کنید.", parent=self.master)
            return

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("SELECT id, fname, username, is_admin FROM users WHERE username=? AND password=?",
                      (username, hashed_password))
            user = c.fetchone()
            if user:
                self.current_user = {"id": user[0], "fname": user[1], "username": user[2], "is_admin": user[3]}
                messagebox.showinfo("ورود موفق", f"خوش آمدید، {self.current_user['fname']}!", parent=self.master)

                self.load_cart_from_db()

                if self.current_user["is_admin"]:
                    self.show_admin_panel()
                else:
                    self.show_user_dashboard()
            else:
                messagebox.showerror("خطا", "نام کاربری یا رمز عبور نادرست است", parent=self.master)
        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در هنگام ورود: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()

    def show_register_screen(self):
        self.clear_frame()
        self.master.title("ثبت‌نام کاربر جدید")

        tk.Label(self.master, text="ثبت‌نام کاربر جدید", bg=BG_COLOR, fg="gold", font=("Vazirmatn", 20, "bold")).pack(
            pady=30)

        register_frame = tk.Frame(self.master, bg=BG_COLOR)
        register_frame.pack(pady=20)

        labels_info = [
            ("نام:", "fname_entry"),
            ("نام خانوادگی:", "lname_entry"),
            ("نام کاربری (یکتا):", "username_entry_reg"),
            ("رمز عبور:", "password_entry_reg"),
            ("آدرس:", "address_entry"),
            ("سن:", "age_entry")
        ]
        self.register_entries = {}
        for i, (lbl_text, entry_name) in enumerate(labels_info):
            tk.Label(register_frame, text=lbl_text, font=FONT, bg=BG_COLOR, fg=TEXT_COLOR).grid(row=i, column=0,
                                                                                                padx=10, pady=5,
                                                                                                sticky="e")
            ent = tk.Entry(register_frame, font=FONT)
            if "رمز عبور" in lbl_text:
                ent.config(show="*")
            ent.grid(row=i, column=1, padx=10, pady=5, sticky="ew")
            self.register_entries[entry_name] = ent
        register_frame.grid_columnconfigure(1, weight=1)

        tk.Button(register_frame, text="ثبت اطلاعات", command=self.submit_registration, bg="lightgreen", fg="black",
                  font=FONT, width=20).grid(row=len(labels_info), column=0, columnspan=2, pady=20)
        tk.Button(register_frame, text="بازگشت به صفحه اصلی", command=self.create_main_screen_widgets, bg=BUTTON_BG,
                  fg=BUTTON_FG, font=FONT, width=20).grid(row=len(labels_info) + 1, column=0, columnspan=2, pady=5)

    def submit_registration(self):
        fname = self.register_entries["fname_entry"].get()
        lname = self.register_entries["lname_entry"].get()
        username = self.register_entries["username_entry_reg"].get()
        password = self.register_entries["password_entry_reg"].get()
        address = self.register_entries["address_entry"].get()
        age_str = self.register_entries["age_entry"].get()

        if not all([fname, lname, username, password, address, age_str]):
            messagebox.showerror("خطا", "لطفاً تمام فیلدها را پر کنید", parent=self.master)
            return

        try:
            age = int(age_str)
            if age <= 0:
                raise ValueError("سن باید عددی مثبت باشد.")
        except ValueError:
            messagebox.showerror("خطا", "سن باید یک عدد معتبر باشد.", parent=self.master)
            return

        hashed_password = self.hash_password(password)

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute(
                "INSERT INTO users (username, password, fname, lname, address, age, is_admin) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (username, hashed_password, fname, lname, address, age, 0))  # New users are not admins
            conn.commit()
            messagebox.showinfo("موفق", "ثبت‌نام با موفقیت انجام شد. می‌توانید وارد شوید.", parent=self.master)
            self.create_main_screen_widgets()  # Go back to main login/register screen
        except sqlite3.IntegrityError:
            messagebox.showerror("خطا", "نام کاربری قبلاً توسط شخص دیگری ثبت شده است.", parent=self.master)
        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در هنگام ثبت‌نام: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()

    def show_admin_panel(self):
        self.clear_frame()
        self.master.title("پنل مدیریت")

        tk.Label(self.master, text=f"پنل مدیریت - {self.current_user['fname']}", bg=BG_COLOR, fg="gold",
                 font=("Vazirmatn", 18, "bold")).pack(pady=20)

        admin_nav_frame = tk.Frame(self.master, bg=BG_COLOR)
        admin_nav_frame.pack(pady=10)

        tk.Button(admin_nav_frame, text="مدیریت محصولات", command=self.show_product_management, bg=BUTTON_BG,
                  fg=BUTTON_FG, font=FONT, width=20).grid(row=0, column=0, padx=10, pady=5)
        tk.Button(admin_nav_frame, text="مدیریت سفارشات", command=self.show_order_management, bg=BUTTON_BG,
                  fg=BUTTON_FG, font=FONT, width=20).grid(row=0, column=1, padx=10, pady=5)
        tk.Button(admin_nav_frame, text="مشاهده همه کاربران", command=self.show_all_users, bg=BUTTON_BG, fg=BUTTON_FG,
                  font=FONT, width=20).grid(row=1, column=0, padx=10, pady=5)  # New button
        tk.Button(admin_nav_frame, text="مشاهده آمار فروش", command=self.show_sales_statistics, bg=BUTTON_BG,
                  fg=BUTTON_FG, font=FONT, width=20).grid(row=1, column=1, padx=10, pady=5)  # New button
        tk.Button(admin_nav_frame, text="خروج", command=self.logout, bg="red", fg="white", font=FONT, width=20).grid(
            row=2, column=0, columnspan=2, pady=15)

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("SELECT COUNT(*) FROM orders")
            order_count = c.fetchone()[0]
            c.execute("SELECT COUNT(*) FROM products")
            product_count = c.fetchone()[0]
            c.execute("SELECT COUNT(*) FROM users WHERE is_admin = 0")
            user_count = c.fetchone()[0]

            tk.Label(self.master, text=f"تعداد کل سفارشات: {order_count}", bg=BG_COLOR, fg="lightgreen",
                     font=FONT).pack(pady=5)
            tk.Label(self.master, text=f"تعداد کل محصولات: {product_count}", bg=BG_COLOR, fg="lightgreen",
                     font=FONT).pack(pady=5)
            tk.Label(self.master, text=f"تعداد کاربران عادی: {user_count}", bg=BG_COLOR, fg="lightgreen",
                     font=FONT).pack(pady=5)

        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در بارگذاری اطلاعات پنل مدیریت: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()

    def show_all_users(self):
        self.clear_frame()
        self.master.title("لیست همه کاربران")

        tk.Label(self.master, text="لیست همه کاربران", bg=BG_COLOR, fg="gold", font=("Vazirmatn", 16, "bold")).pack(
            pady=10)
        tk.Button(self.master, text="برگشت به پنل مدیر", command=self.show_admin_panel, bg=BUTTON_BG, fg=BUTTON_FG,
                  font=FONT).pack(pady=10)


        user_list_container = tk.Frame(self.master, bg=BG_COLOR)
        user_list_container.pack(pady=10, fill="both", expand=True, padx=20)
        col_widths = {
            "username": 15,  # Adjust based on expected max username length
            "fname": 10,
            "lname": 15,
            "address": 30,
            "age": 4,
            "is_admin": 6
        }

        header_username = "نام کاربری".ljust(col_widths['username'])
        header_fname = "نام".ljust(col_widths['fname'])
        header_lname = "نام خانوادگی".ljust(col_widths['lname'])
        header_address = "آدرس".ljust(col_widths['address'])
        header_age = "سن".ljust(col_widths['age'])
        header_is_admin = "ادمین".ljust(col_widths['is_admin'])

        header_text = f"{header_username} | {header_fname} | {header_lname} | {header_address} | {header_age} | {header_is_admin}"
        header_line = "-" * len(header_text)

        tk.Label(user_list_container, text=header_text, font=FONT, bg=BG_COLOR, fg="lightblue", anchor="w").pack(
            fill="x", padx=5)
        tk.Label(user_list_container, text=header_line, font=FONT, bg=BG_COLOR, fg="gray", anchor="w").pack(fill="x",
                                                                                                            padx=5)

        user_list_text = scrolledtext.ScrolledText(user_list_container, width=100, height=20, font=FONT, bg="#1f2d40",
                                                   fg=TEXT_COLOR, insertbackground=TEXT_COLOR)
        user_list_text.pack(fill="both", expand=True)
        user_list_text.config(state=tk.DISABLED)

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("SELECT username, fname, lname, address, age, is_admin FROM users ORDER BY username")
            users = c.fetchall()

            user_list_text.config(state=tk.NORMAL)
            user_list_text.delete(1.0, tk.END)

            if users:
                for user in users:
                    is_admin_text = "بله" if user[5] == 1 else "خیر"
                    line = (
                        f"{str(user[0]).ljust(col_widths['username'])} | "
                        f"{str(user[1]).ljust(col_widths['fname'])} | "
                        f"{str(user[2]).ljust(col_widths['lname'])} | "
                        f"{str(user[3]).ljust(col_widths['address'])} | "
                        f"{str(user[4]).ljust(col_widths['age'])} | "
                        f"{is_admin_text.ljust(col_widths['is_admin'])}\n"
                    )
                    user_list_text.insert(tk.END, line)
            else:
                user_list_text.insert(tk.END, "هیچ کاربری ثبت نشده است.\n")
        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در بارگذاری لیست کاربران: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()
        user_list_text.config(state=tk.DISABLED)

    def show_sales_statistics(self):
        self.clear_frame()
        self.master.title("آمار فروش")

        tk.Label(self.master, text="آمار فروش بر اساس دسته‌بندی", bg=BG_COLOR, fg="gold",
                 font=("Vazirmatn", 16, "bold")).pack(pady=10)
        tk.Button(self.master, text="برگشت به پنل مدیر", command=self.show_admin_panel, bg=BUTTON_BG, fg=BUTTON_FG,
                  font=FONT).pack(pady=10)

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("""
                SELECT p.category, SUM(o.quantity) AS total_sold_quantity
                FROM orders o
                JOIN products p ON o.product_id = p.id
                GROUP BY p.category
                ORDER BY total_sold_quantity DESC
            """)
            sales_data = c.fetchall()

            if sales_data:
                categories_raw = [item[0] for item in sales_data]
                quantities = [item[1] for item in sales_data]


                categories = [get_display(arabic_reshaper.reshape(cat)) for cat in categories_raw]

                fig = plt.Figure(figsize=(7, 5), dpi=100)
                ax = fig.add_subplot(111)


                ax.bar(categories, quantities, color='skyblue')


                title_text = get_display(arabic_reshaper.reshape('تعداد محصولات فروخته شده بر اساس دسته‌بندی'))
                xlabel_text = get_display(arabic_reshaper.reshape('دسته‌بندی'))
                ylabel_text = get_display(arabic_reshaper.reshape('تعداد فروش'))

                ax.set_title(title_text, fontname=MATPLOTLIB_PERSIAN_FONT, fontsize=14)
                ax.set_xlabel(xlabel_text, fontname=MATPLOTLIB_PERSIAN_FONT, fontsize=12)
                ax.set_ylabel(ylabel_text, fontname=MATPLOTLIB_PERSIAN_FONT, fontsize=12)


                ax.set_xticks(categories)
                ax.set_xticklabels(categories, rotation=45, ha='right', fontname=MATPLOTLIB_PERSIAN_FONT,
                                   fontsize=10)
                ax.tick_params(axis='y', labelsize=10)
                ax.grid(axis='y', linestyle='--', alpha=0.7)
                fig.tight_layout()


                canvas = FigureCanvasTkAgg(fig, master=self.master)
                canvas_widget = canvas.get_tk_widget()
                canvas_widget.pack(pady=20, padx=20, expand=True, fill=tk.BOTH)
                canvas.draw()

            else:
                tk.Label(self.master, text="هیچ داده فروشی برای نمایش وجود ندارد.", bg=BG_COLOR, fg=TEXT_COLOR,
                         font=FONT).pack(pady=20)

        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در بارگذاری آمار فروش: {e}", parent=self.master)
        except Exception as e:
            messagebox.showerror("خطا",
                                 f"خطا در ترسیم نمودار: {e}\nلطفاً اطمینان حاصل کنید که Matplotlib، python-bidi، arabic_reshaper و یک فونت فارسی معتبر نصب شده‌اند.",
                                 parent=self.master)
        finally:
            if conn:
                conn.close()

    def show_product_management(self):
        self.clear_frame()
        self.master.title("مدیریت محصولات")

        tk.Label(self.master, text="مدیریت محصولات", bg=BG_COLOR, fg="gold", font=("Vazirmatn", 16, "bold")).pack(
            pady=10)

        product_input_frame = tk.Frame(self.master, bg=BG_COLOR)
        product_input_frame.pack(pady=10)

        tk.Label(product_input_frame, text="نام محصول:", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT).grid(row=0, column=0,
                                                                                                     padx=5, pady=5,
                                                                                                     sticky="e")
        self.product_name_entry = tk.Entry(product_input_frame, font=FONT)
        self.product_name_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(product_input_frame, text="دسته‌بندی:", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT).grid(row=1, column=0,
                                                                                                     padx=5, pady=5,
                                                                                                     sticky="e")
        self.product_category_entry = tk.Entry(product_input_frame, font=FONT)
        self.product_category_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(product_input_frame, text="قیمت (تومان):", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT).grid(row=2, column=0,
                                                                                                        padx=5, pady=5,
                                                                                                        sticky="e")
        self.product_price_entry = tk.Entry(product_input_frame, font=FONT)
        self.product_price_entry.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(product_input_frame, text="توضیحات:", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT).grid(row=3, column=0,
                                                                                                   padx=5, pady=5,
                                                                                                   sticky="e")
        self.product_desc_entry = tk.Entry(product_input_frame, font=FONT)
        self.product_desc_entry.grid(row=3, column=1, padx=5, pady=5)

        tk.Label(product_input_frame, text="موجودی:", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT).grid(row=4, column=0,
                                                                                                  padx=5, pady=5,
                                                                                                  sticky="e")
        self.product_stock_entry = tk.Entry(product_input_frame, font=FONT)
        self.product_stock_entry.grid(row=4, column=1, padx=5, pady=5)

        tk.Label(product_input_frame, text="مسیر عکس:", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT).grid(row=5, column=0,
                                                                                                    padx=5, pady=5,
                                                                                                    sticky="e")
        self.product_image_entry = tk.Entry(product_input_frame, font=FONT)
        self.product_image_entry.grid(row=5, column=1, padx=5, pady=5)

        product_btn_frame = tk.Frame(self.master, bg=BG_COLOR)
        product_btn_frame.pack(pady=10)
        tk.Button(product_btn_frame, text="افزودن محصول", command=self.add_product, bg="lightgreen", fg="black",
                  font=FONT).grid(row=0, column=0, padx=5)
        tk.Button(product_btn_frame, text="به‌روزرسانی محصول", command=self.update_product, bg="orange", fg="black",
                  font=FONT).grid(row=0, column=1, padx=5)
        tk.Button(product_btn_frame, text="حذف محصول", command=self.delete_product, bg="red", fg="white",
                  font=FONT).grid(row=0, column=2, padx=5)
        tk.Button(product_btn_frame, text="برگشت به پنل مدیر", command=self.show_admin_panel, bg=BUTTON_BG,
                  fg=BUTTON_FG, font=FONT).grid(row=0, column=3, padx=5)

        tk.Label(self.master, text="لیست محصولات", bg=BG_COLOR, fg="lightblue", font=("Vazirmatn", 14, "bold")).pack(
            pady=10)
        self.product_list_text = scrolledtext.ScrolledText(self.master, width=90, height=15, font=FONT, bg="#1f2d40",
                                                           fg=TEXT_COLOR, insertbackground=TEXT_COLOR)
        self.product_list_text.pack(pady=10)
        self.product_list_text.config(state=tk.DISABLED)

        self.load_products_admin()

    def load_products_admin(self):
        self.product_list_text.config(state=tk.NORMAL)
        self.product_list_text.delete(1.0, tk.END)
        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("SELECT id, name, category, price, stock, description, image_path FROM products")
            products = c.fetchall()
            if products:
                self.product_list_text.insert(tk.END,
                                              "ID | نام               | دسته   | قیمت (تومان) | موجودی | توضیحات      | مسیر عکس\n")
                self.product_list_text.insert(tk.END,
                                              "------------------------------------------------------------------------------------------------------------------------------------------------------\n")
                for prod in products:
                    self.product_list_text.insert(tk.END,
                                                  f"{prod[0]:<3} | {prod[1]:<15} | {prod[2]:<6} | {prod[3]:<12.0f} | {prod[4]:<6} | {prod[5]:<12} | {prod[6]}\n")
            else:
                self.product_list_text.insert(tk.END, "هیچ محصولی ثبت نشده است.\n")
        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در بارگذاری محصولات: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()
        self.product_list_text.config(state=tk.DISABLED)

    def add_product(self):
        name = self.product_name_entry.get()
        category = self.product_category_entry.get()
        price_str = self.product_price_entry.get()
        desc = self.product_desc_entry.get()
        stock_str = self.product_stock_entry.get()
        image_path = self.product_image_entry.get()

        if not all([name, category, price_str, desc, stock_str, image_path]):
            messagebox.showerror("خطا", "لطفاً تمام فیلدها را پر کنید.", parent=self.master)
            return

        try:
            price = float(price_str)
            stock = int(stock_str)
            if price <= 0 or stock < 0:
                raise ValueError("قیمت باید مثبت و موجودی غیر منفی باشد.")
        except ValueError as e:
            messagebox.showerror("خطا", f"ورودی نامعتبر برای قیمت یا موجودی: {e}", parent=self.master)
            return

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute(
                "INSERT INTO products (name, category, price, description, stock, image_path) VALUES (?, ?, ?, ?, ?, ?)",
                (name, category, price, desc, stock, image_path))
            conn.commit()
            messagebox.showinfo("موفق", "محصول با موفقیت اضافه شد.", parent=self.master)
            self.load_products_admin()
            # Clear entries
            self.product_name_entry.delete(0, tk.END)
            self.product_category_entry.delete(0, tk.END)
            self.product_price_entry.delete(0, tk.END)
            self.product_desc_entry.delete(0, tk.END)
            self.product_stock_entry.delete(0, tk.END)
            self.product_image_entry.delete(0, tk.END)
        except sqlite3.IntegrityError:
            messagebox.showerror("خطا", "محصولی با این نام قبلاً ثبت شده است.", parent=self.master)
        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در افزودن محصول: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()

    def update_product(self):
        name = self.product_name_entry.get()
        category = self.product_category_entry.get()
        price_str = self.product_price_entry.get()
        desc = self.product_desc_entry.get()
        stock_str = self.product_stock_entry.get()
        image_path = self.product_image_entry.get()

        if not name:
            messagebox.showerror("خطا", "لطفاً نام محصول را برای به‌روزرسانی وارد کنید.", parent=self.master)
            return

        try:
            price = float(price_str) if price_str else None
            stock = int(stock_str) if stock_str else None
            if (price is not None and price <= 0) or (stock is not None and stock < 0):
                raise ValueError("قیمت باید مثبت و موجودی غیر منفی باشد.")
        except ValueError as e:
            messagebox.showerror("خطا", f"ورودی نامعتبر برای قیمت یا موجودی: {e}", parent=self.master)
            return

        updates = []
        params = []
        if category:
            updates.append("category = ?")
            params.append(category)
        if price is not None:
            updates.append("price = ?")
            params.append(price)
        if desc:
            updates.append("description = ?")
            params.append(desc)
        if stock is not None:
            updates.append("stock = ?")
            params.append(stock)
        if image_path:
            updates.append("image_path = ?")
            params.append(image_path)

        if not updates:
            messagebox.showinfo("اطلاعات", "هیچ فیلدی برای به‌روزرسانی وارد نشده است.", parent=self.master)
            return

        params.append(name)  # For the WHERE clause

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute(f"UPDATE products SET {', '.join(updates)} WHERE name = ?", tuple(params))
            if c.rowcount > 0:
                conn.commit()
                messagebox.showinfo("موفق", "محصول با موفقیت به‌روزرسانی شد.", parent=self.master)
                self.load_products_admin()
            else:
                messagebox.showerror("خطا", "محصولی با این نام یافت نشد.", parent=self.master)
        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در به‌روزرسانی محصول: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()

    def delete_product(self):
        name = self.product_name_entry.get()
        if not name:
            messagebox.showerror("خطا", "لطفاً نام محصول را برای حذف وارد کنید.", parent=self.master)
            return

        if not messagebox.askyesno("تایید حذف", f"آیا از حذف محصول '{name}' مطمئن هستید؟", parent=self.master):
            return

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("DELETE FROM products WHERE name = ?", (name,))
            if c.rowcount > 0:
                conn.commit()
                messagebox.showinfo("موفق", "محصول با موفقیت حذف شد.", parent=self.master)
                self.load_products_admin()
                self.product_name_entry.delete(0, tk.END)
                self.product_category_entry.delete(0, tk.END)
                self.product_price_entry.delete(0, tk.END)
                self.product_desc_entry.delete(0, tk.END)
                self.product_stock_entry.delete(0, tk.END)
                self.product_image_entry.delete(0, tk.END)
            else:
                messagebox.showerror("خطا", "محصولی با این نام یافت نشد.", parent=self.master)
        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در حذف محصول: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()

    def show_order_management(self):
        self.clear_frame()
        self.master.title("مدیریت سفارشات")

        tk.Label(self.master, text="مدیریت سفارشات", bg=BG_COLOR, fg="gold", font=("Vazirmatn", 16, "bold")).pack(
            pady=10)

        order_filter_frame = tk.Frame(self.master, bg=BG_COLOR)
        order_filter_frame.pack(pady=10)

        tk.Label(order_filter_frame, text="فیلتر با نام کاربری کاربر:", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT).grid(
            row=0, column=0, padx=5)
        self.order_filter_username_entry = tk.Entry(order_filter_frame, font=FONT)
        self.order_filter_username_entry.grid(row=0, column=1, padx=5)
        tk.Button(order_filter_frame, text="اعمال فیلتر", command=self.load_orders_admin, bg=BUTTON_BG, fg=BUTTON_FG,
                  font=FONT).grid(row=0, column=2, padx=5)
        tk.Button(order_filter_frame, text="نمایش همه",
                  command=lambda: (self.order_filter_username_entry.delete(0, tk.END), self.load_orders_admin()),
                  bg=BUTTON_BG, fg=BUTTON_FG, font=FONT).grid(row=0, column=3, padx=5)

        tk.Button(self.master, text="برگشت به پنل مدیر", command=self.show_admin_panel, bg=BUTTON_BG, fg=BUTTON_FG,
                  font=FONT).pack(pady=10)

        self.order_list_text = scrolledtext.ScrolledText(self.master, width=100, height=20, font=FONT, bg="#1f2d40",
                                                         fg=TEXT_COLOR, insertbackground=TEXT_COLOR)
        self.order_list_text.pack(pady=10)
        self.order_list_text.config(state=tk.DISABLED)

        self.load_orders_admin()

    def load_orders_admin(self):
        self.order_list_text.config(state=tk.NORMAL)
        self.order_list_text.delete(1.0, tk.END)
        filter_username = self.order_filter_username_entry.get().strip()

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            if filter_username:
                c.execute("""
                    SELECT o.id, u.username, o.product_name, o.quantity, o.total_price, o.order_date
                    FROM orders o
                    JOIN users u ON o.user_id = u.id
                    WHERE u.username = ?
                    ORDER BY o.order_date DESC
                """, (filter_username,))
            else:
                c.execute("""
                    SELECT o.id, u.username, o.product_name, o.quantity, o.total_price, o.order_date
                    FROM orders o
                    JOIN users u ON o.user_id = u.id
                    ORDER BY o.order_date DESC
                """)
            orders = c.fetchall()

            if orders:
                self.order_list_text.insert(tk.END,
                                            "ID | نام کاربری کاربر | نام محصول         | تعداد | مجموع قیمت (تومان) | تاریخ سفارش\n")
                self.order_list_text.insert(tk.END,
                                            "--------------------------------------------------------------------------------------------------------------------------\n")
                for order in orders:
                    self.order_list_text.insert(tk.END,
                                                f"{order[0]:<3} | {order[1]:<17} | {order[2]:<17} | {order[3]:<5} | {order[4]:<18.0f} | {order[5]}\n")
            else:
                self.order_list_text.insert(tk.END, "هیچ سفارشی یافت نشد.\n")
        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در بارگذاری سفارشات: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()
        self.order_list_text.config(state=tk.DISABLED)

    def show_user_dashboard(self):
        self.clear_frame()
        self.master.title(f"داشبورد کاربر: {self.current_user['fname']}")

        tk.Label(self.master, text=f"خوش آمدید، {self.current_user['fname']}!", bg=BG_COLOR, fg="gold",
                 font=("Vazirmatn", 20, "bold")).pack(pady=30)

        user_nav_frame = tk.Frame(self.master, bg=BG_COLOR)
        user_nav_frame.pack(pady=20)

        tk.Button(user_nav_frame, text="دسته‌بندی‌ها", command=self.show_categories, bg=BUTTON_BG, fg=BUTTON_FG,
                  font=("Vazirmatn", 16), width=20, height=2).grid(row=0, column=0, padx=20)
        tk.Button(user_nav_frame, text="نمایش همه محصولات", command=lambda: self.show_products_for_user(), bg=BUTTON_BG,
                  fg=BUTTON_FG, font=("Vazirmatn", 16), width=20, height=2).grid(row=0, column=1, padx=20)
        tk.Button(user_nav_frame, text="سفارشات من", command=self.show_user_orders, bg=BUTTON_BG, fg=BUTTON_FG,
                  font=("Vazirmatn", 16), width=20, height=2).grid(row=1, column=0, columnspan=2, pady=10)
        tk.Button(user_nav_frame, text="خروج", command=self.logout, bg="red", fg="white", font=("Vazirmatn", 16),
                  width=20, height=2).grid(row=2, column=0, columnspan=2, pady=20)

    def show_categories(self):
        self.clear_frame()
        self.master.title("دسته‌بندی محصولات")

        tk.Label(self.master, text="دسته‌بندی محصولات", bg=BG_COLOR, fg="gold", font=("Vazirmatn", 20, "bold")).pack(
            pady=30)

        categories_frame = tk.Frame(self.master, bg=BG_COLOR)
        categories_frame.pack(pady=20)

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("SELECT DISTINCT category FROM products ORDER BY category")
            categories = c.fetchall()

            row = 0
            col = 0
            for cat in categories:
                cat_name = cat[0]
                tk.Button(categories_frame, text=cat_name,
                          command=lambda cn=cat_name: self.show_products_for_user(category=cn),
                          bg=BUTTON_BG, fg=BUTTON_FG, font=("Vazirmatn", 14), width=18, height=2).grid(row=row,
                                                                                                       column=col,
                                                                                                       padx=15, pady=10)
                col += 1
                if col > 2:
                    col = 0
                    row += 1
        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در بارگذاری دسته‌بندی‌ها: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()

        tk.Button(self.master, text="بازگشت به داشبورد", command=self.show_user_dashboard, bg="gray", fg="white",
                  font=FONT, width=20).pack(pady=30)

    def show_products_for_user(self, category=None):
        self.clear_frame()
        self.master.title("محصولات فروشگاه" if category is None else f"محصولات دسته‌بندی: {category}")

        title_text = "همه محصولات موجود" if category is None else f"محصولات {category}"
        tk.Label(self.master, text=title_text, bg=BG_COLOR, fg="gold", font=("Vazirmatn", 20, "bold")).pack(pady=20)


        products_display_frame = tk.Frame(self.master, bg=BG_COLOR)
        products_display_frame.pack(expand=True, fill="both", padx=10, pady=10)
        product_canvas = tk.Canvas(products_display_frame, bg=BG_COLOR, highlightthickness=0)
        product_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        product_scrollbar = tk.Scrollbar(products_display_frame, orient="vertical", command=product_canvas.yview)
        product_scrollbar.pack(side=tk.RIGHT, fill="y")

        product_canvas.configure(yscrollcommand=product_scrollbar.set)
        product_canvas.bind('<Configure>', lambda e: product_canvas.configure(scrollregion=product_canvas.bbox("all")))

        self.products_inner_frame = tk.Frame(product_canvas, bg=BG_COLOR)
        product_canvas.create_window((0, 0), window=self.products_inner_frame, anchor="nw")

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            if category:
                c.execute(
                    "SELECT id, name, price, description, stock, image_path FROM products WHERE category = ? AND stock > 0",
                    (category,))
            else:
                c.execute("SELECT id, name, price, description, stock, image_path FROM products WHERE stock > 0")
            products = c.fetchall()

            row = 0
            col = 0
            self.product_images = []  # Keep references to avoid garbage collection
            for prod_id, name, price, desc, stock, img_path in products:
                prod_frame = tk.Frame(self.products_inner_frame, bg="#1f2d40", bd=2, relief="groove", padx=10, pady=10)
                prod_frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")


                try:
                    img = Image.open(img_path)
                    img = img.resize((100, 100), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    self.product_images.append(photo)
                    img_label = tk.Label(prod_frame, image=photo, bg="#1f2d40")
                    img_label.image = photo
                    img_label.pack(pady=5)
                except FileNotFoundError:
                    tk.Label(prod_frame, text="عکس موجود نیست", fg="red", bg="#1f2d40", font=FONT).pack(pady=5)
                except Exception as e:
                    tk.Label(prod_frame, text=f"خطا در بارگذاری عکس: {e}", fg="red", bg="#1f2d40", font=FONT).pack(
                        pady=5)

                tk.Label(prod_frame, text=name, font=("Vazirmatn", 14, "bold"), fg="gold", bg="#1f2d40").pack(pady=2)
                tk.Label(prod_frame, text=f"قیمت: {price:,.0f} تومان", font=FONT, fg="lightgreen", bg="#1f2d40").pack(
                    pady=2)
                tk.Label(prod_frame, text=f"موجودی: {stock}", font=FONT, fg=TEXT_COLOR, bg="#1f2d40").pack(pady=2)

                # +/- Buttons and current cart quantity
                cart_quantity_frame = tk.Frame(prod_frame, bg="#1f2d40")
                cart_quantity_frame.pack(pady=5)

                current_cart_qty = self.cart_items.get(prod_id, 0)
                qty_label = tk.Label(cart_quantity_frame, text=f"تعداد در سبد: {current_cart_qty}", font=FONT,
                                     fg="cyan", bg="#1f2d40")
                qty_label.pack(side=tk.LEFT, padx=5)

                tk.Button(cart_quantity_frame, text="+",
                          command=lambda p_id=prod_id, p_name=name, p_price=price, p_stock=stock,
                                         q_lbl=qty_label: self.add_to_cart(p_id, p_name, p_price, p_stock, q_lbl),
                          width=3, font=("Vazirmatn", 10, "bold"), bg="green", fg="white").pack(side=tk.LEFT, padx=2)
                tk.Button(cart_quantity_frame, text="-",
                          command=lambda p_id=prod_id, q_lbl=qty_label: self.remove_from_cart(p_id, q_lbl),
                          width=3, font=("Vazirmatn", 10, "bold"), bg="red", fg="white").pack(side=tk.LEFT, padx=2)

                col += 1
                if col > 3:
                    col = 0
                    row += 1

            for i in range(col):
                self.products_inner_frame.grid_columnconfigure(i, weight=1)

            if not products:
                tk.Label(self.products_inner_frame, text="هیچ محصولی در این دسته‌بندی موجود نیست.", bg=BG_COLOR,
                         fg=TEXT_COLOR, font=FONT).pack(pady=20)

        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در بارگذاری محصولات: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()


        nav_buttons_frame = tk.Frame(self.master, bg=BG_COLOR)
        nav_buttons_frame.pack(pady=20)

        tk.Button(nav_buttons_frame, text="مشاهده سبد خرید", command=self.show_shopping_cart, bg="lightblue",
                  fg="black", font=("Vazirmatn", 14), width=20, height=2).grid(row=0, column=0, padx=20)
        tk.Button(nav_buttons_frame, text="بازگشت به دسته‌بندی‌ها", command=self.show_categories, bg="gray", fg="white",
                  font=("Vazirmatn", 14), width=20, height=2).grid(row=0, column=1, padx=20)
        tk.Button(nav_buttons_frame, text="بازگشت به داشبورد", command=self.show_user_dashboard, bg="gray", fg="white",
                  font=("Vazirmatn", 14), width=20, height=2).grid(row=0, column=2, padx=20)

    def add_to_cart(self, product_id, product_name, product_price, current_stock, qty_label):
        if not self.current_user:
            messagebox.showerror("خطا", "لطفاً برای افزودن محصول به سبد خرید ابتدا وارد شوید.", parent=self.master)
            return

        current_qty_in_cart = self.cart_items.get(product_id, 0)
        if current_qty_in_cart >= current_stock:
            messagebox.showwarning("موجودی ناکافی",
                                   f"تمام موجودی '{product_name}' ({current_stock} عدد) در سبد خرید شماست یا موجودی به اتمام رسیده است.",
                                   parent=self.master)
            return

        self.cart_items[product_id] = current_qty_in_cart + 1
        qty_label.config(text=f"تعداد در سبد: {self.cart_items[product_id]}")
        messagebox.showinfo("افزودن به سبد", f"'{product_name}' به سبد خرید اضافه شد.", parent=self.master)
        self.save_cart_to_db()

    def remove_from_cart(self, product_id, qty_label):
        if not self.current_user:
            messagebox.showerror("خطا", "لطفاً برای حذف محصول از سبد خرید ابتدا وارد شوید.", parent=self.master)
            return

        if product_id in self.cart_items:
            self.cart_items[product_id] -= 1
            if self.cart_items[product_id] <= 0:
                del self.cart_items[product_id]
            qty_label.config(text=f"تعداد در سبد: {self.cart_items.get(product_id, 0)}")
            messagebox.showinfo("حذف از سبد", "محصول از سبد خرید شما کم شد.", parent=self.master)
            self.save_cart_to_db()
        else:
            messagebox.showwarning("سبد خرید", "این محصول در سبد خرید شما نیست.", parent=self.master)

    def save_cart_to_db(self):
        if not self.current_user:
            return

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("DELETE FROM cart WHERE user_id = ?", (self.current_user['id'],))
            for product_id, quantity in self.cart_items.items():
                if quantity > 0:
                    c.execute("INSERT INTO cart (user_id, product_id, quantity) VALUES (?, ?, ?)",
                              (self.current_user['id'], product_id, quantity))
            conn.commit()
        except sqlite3.Error as e:
            print(f"Error saving cart to DB: {e}")
            messagebox.showerror("خطای پایگاه داده", "خطا در ذخیره سبد خرید.", parent=self.master)
        finally:
            if conn:
                conn.close()

    def load_cart_from_db(self):
        self.cart_items = {}
        if not self.current_user:
            return

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("SELECT product_id, quantity FROM cart WHERE user_id = ?", (self.current_user['id'],))
            items = c.fetchall()
            for product_id, quantity in items:
                self.cart_items[product_id] = quantity
        except sqlite3.Error as e:
            print(f"Error loading cart from DB: {e}")
            messagebox.showerror("خطای پایگاه داده", "خطا در بارگذاری سبد خرید.", parent=self.master)
        finally:
            if conn:
                conn.close()

    def show_shopping_cart(self):
        self.clear_frame()
        self.master.title("سبد خرید شما")

        tk.Label(self.master, text="سبد خرید شما", bg=BG_COLOR, fg="gold", font=("Vazirmatn", 20, "bold")).pack(pady=30)

        cart_frame = tk.Frame(self.master, bg="#1f2d40", bd=2, relief="sunken")
        cart_frame.pack(pady=10, fill="both", expand=True, padx=20)


        tk.Label(cart_frame, text="محصول", font=("Vazirmatn", 14, "bold"), fg="white", bg="#1f2d40").grid(row=0,
                                                                                                          column=0,
                                                                                                          padx=5,
                                                                                                          pady=5,
                                                                                                          sticky="w")
        tk.Label(cart_frame, text="قیمت واحد", font=("Vazirmatn", 14, "bold"), fg="white", bg="#1f2d40").grid(row=0,
                                                                                                              column=1,
                                                                                                              padx=5,
                                                                                                              pady=5,
                                                                                                              sticky="e")
        tk.Label(cart_frame, text="تعداد", font=("Vazirmatn", 14, "bold"), fg="white", bg="#1f2d40").grid(row=0,
                                                                                                          column=2,
                                                                                                          padx=5,
                                                                                                          pady=5,
                                                                                                          sticky="e")
        tk.Label(cart_frame, text="قیمت کل", font=("Vazirmatn", 14, "bold"), fg="white", bg="#1f2d40").grid(row=0,
                                                                                                            column=3,
                                                                                                            padx=5,
                                                                                                            pady=5,
                                                                                                            sticky="e")

        total_cart_price = 0
        row_num = 1

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()

            if not self.cart_items:
                tk.Label(cart_frame, text="سبد خرید شما خالی است.", font=FONT, fg=TEXT_COLOR, bg="#1f2d40").grid(
                    row=row_num, column=0, columnspan=4, pady=20)
                row_num += 1
            else:
                for product_id, quantity in list(
                        self.cart_items.items()):
                    c.execute("SELECT name, price, stock FROM products WHERE id = ?", (product_id,))
                    product = c.fetchone()
                    if product and quantity > 0:
                        prod_name, prod_price, current_stock = product
                        if quantity > current_stock:
                            messagebox.showwarning("توجه",
                                                   f"موجودی '{prod_name}' کاهش یافته. تعداد در سبد به {current_stock} تغییر یافت.",
                                                   parent=self.master)
                            quantity = current_stock
                            self.cart_items[product_id] = quantity
                            self.save_cart_to_db()

                        if quantity == 0:
                            if product_id in self.cart_items:
                                del self.cart_items[product_id]
                                self.save_cart_to_db()
                            continue

                        item_total = prod_price * quantity
                        total_cart_price += item_total

                        tk.Label(cart_frame, text=prod_name, font=FONT, fg=TEXT_COLOR, bg="#1f2d40").grid(row=row_num,
                                                                                                          column=0,
                                                                                                          padx=5,
                                                                                                          pady=2,
                                                                                                          sticky="w")
                        tk.Label(cart_frame, text=f"{prod_price:,.0f} تومان", font=FONT, fg="lightgreen",
                                 bg="#1f2d40").grid(row=row_num, column=1, padx=5, pady=2, sticky="e")


                        qty_controls_frame = tk.Frame(cart_frame, bg="#1f2d40")
                        qty_controls_frame.grid(row=row_num, column=2, padx=5, pady=2, sticky="e")


                        qty_label = tk.Label(qty_controls_frame, text=f"{quantity}", font=FONT, fg="cyan", bg="#1f2d40")
                        qty_label.pack(side=tk.LEFT, padx=2)


                        add_button = tk.Button(qty_controls_frame, text="+",
                                               command=lambda p_id=product_id, c_stock=current_stock,
                                                              q_lbl=qty_label: self.update_cart_item_quantity(p_id, 1,
                                                                                                              c_stock,
                                                                                                              q_lbl),
                                               width=2, font=("Vazirmatn", 8, "bold"), bg="green", fg="white")
                        add_button.pack(side=tk.LEFT, padx=1)

                        minus_button = tk.Button(qty_controls_frame, text="-", command=lambda p_id=product_id,
                                                                                              q_lbl=qty_label: self.update_cart_item_quantity(
                            p_id, -1, None, q_lbl),
                                                 width=2, font=("Vazirmatn", 8, "bold"), bg="red", fg="white")
                        minus_button.pack(side=tk.LEFT, padx=1)

                        tk.Label(cart_frame, text=f"{item_total:,.0f} تومان", font=FONT, fg="lightgreen",
                                 bg="#1f2d40").grid(row=row_num, column=3, padx=5, pady=2, sticky="e")
                        row_num += 1
        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در بارگذاری سبد خرید: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()


        tk.Label(cart_frame, text="مجموع سبد خرید:", font=("Vazirmatn", 16, "bold"), fg="gold", bg="#1f2d40").grid(
            row=row_num, column=0, columnspan=2, padx=5, pady=15, sticky="w")
        self.total_price_label = tk.Label(cart_frame, text=f"{total_cart_price:,.0f} تومان",
                                          font=("Vazirmatn", 16, "bold"), fg="gold", bg="#1f2d40")
        self.total_price_label.grid(row=row_num, column=3, padx=5, pady=15, sticky="e")

        cart_frame.grid_columnconfigure(0, weight=1)
        cart_frame.grid_columnconfigure(1, weight=0)
        cart_frame.grid_columnconfigure(2, weight=0)
        cart_frame.grid_columnconfigure(3, weight=0)


        button_frame = tk.Frame(self.master, bg=BG_COLOR)
        button_frame.pack(pady=20)

        tk.Button(button_frame, text="پرداخت", command=self.show_payment_screen, bg="lightgreen", fg="black",
                  font=("Vazirmatn", 14), width=20, height=2,
                  state=tk.NORMAL if total_cart_price > 0 else tk.DISABLED).grid(row=0, column=0,
                                                                                 padx=20)  # Disable if cart is empty
        tk.Button(button_frame, text="بازگشت به محصولات", command=lambda: self.show_products_for_user(), bg="gray",
                  fg="white", font=("Vazirmatn", 14), width=20, height=2).grid(row=0, column=1, padx=20)

    def update_cart_item_quantity(self, product_id, change, current_stock_limit, qty_label):
        current_qty = self.cart_items.get(product_id, 0)
        new_qty = current_qty + change

        if change > 0:
            if current_stock_limit is not None and new_qty > current_stock_limit:
                messagebox.showwarning("موجودی ناکافی", f"فقط {current_stock_limit} عدد از این محصول موجود است.",
                                       parent=self.master)
                return
        elif change < 0:
            if new_qty < 0:
                new_qty = 0

        if new_qty == 0:
            if product_id in self.cart_items:
                del self.cart_items[product_id]
                self.show_shopping_cart()
                return
        else:
            self.cart_items[product_id] = new_qty
        qty_label.config(text=f"{self.cart_items.get(product_id, 0)}")
        self.save_cart_to_db()
        self.update_cart_total_display()

    def update_cart_total_display(self):
        total_cart_price = 0
        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            for product_id, quantity in self.cart_items.items():
                c.execute("SELECT price FROM products WHERE id = ?", (product_id,))
                product_price = c.fetchone()
                if product_price:
                    total_cart_price += product_price[0] * quantity
        except sqlite3.Error as e:
            print(f"Error calculating cart total: {e}")
        finally:
            if conn:
                conn.close()
        if hasattr(self, 'total_price_label') and self.total_price_label.winfo_exists():
            self.total_price_label.config(text=f"{total_cart_price:,.0f} تومان")
        if hasattr(self, 'master'):
            for widget in self.master.winfo_children():
                if isinstance(widget, tk.Frame):
                    for button in widget.winfo_children():
                        if isinstance(button, tk.Button) and button.cget('text') == 'پرداخت':
                            button.config(state=tk.NORMAL if total_cart_price > 0 else tk.DISABLED)
                            return

    def show_payment_screen(self):
        if not self.cart_items:
            messagebox.showwarning("سبد خرید خالی", "سبد خرید شما خالی است. لطفا قبل از پرداخت محصولی اضافه کنید.",
                                   parent=self.master)
            return

        self.clear_frame()
        self.master.title("اطلاعات پرداخت")

        tk.Label(self.master, text="تکمیل اطلاعات پرداخت", bg=BG_COLOR, fg="gold", font=("Vazirmatn", 20, "bold")).pack(
            pady=30)

        payment_frame = tk.Frame(self.master, bg=BG_COLOR)
        payment_frame.pack(pady=20)


        tk.Label(payment_frame, text="شماره کارت:", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT).grid(row=0, column=0,
                                                                                                padx=10, pady=5,
                                                                                                sticky="e")
        self.card_number_entry = tk.Entry(payment_frame, font=FONT)
        self.card_number_entry.grid(row=0, column=1, padx=10, pady=5, sticky="ew")

        tk.Label(payment_frame, text="CVV2:", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT).grid(row=1, column=0, padx=10,
                                                                                          pady=5, sticky="e")
        self.cvv2_entry = tk.Entry(payment_frame, font=FONT, show="*")
        self.cvv2_entry.grid(row=1, column=1, padx=10, pady=5, sticky="ew")

        tk.Label(payment_frame, text="تاریخ انقضا (MM/YY شمسی):", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT).grid(row=2,
                                                                                                              column=0,
                                                                                                              padx=10,
                                                                                                              pady=5,
                                                                                                              sticky="e")
        exp_frame = tk.Frame(payment_frame, bg=BG_COLOR)
        exp_frame.grid(row=2, column=1, padx=10, pady=5, sticky="ew")
        self.exp_month_entry = tk.Entry(exp_frame, font=FONT, width=5)
        self.exp_month_entry.pack(side=tk.LEFT, padx=2)
        tk.Label(exp_frame, text="/", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT).pack(side=tk.LEFT)
        self.exp_year_entry = tk.Entry(exp_frame, font=FONT, width=5)
        self.exp_year_entry.pack(side=tk.LEFT, padx=2)

        tk.Label(payment_frame, text="رمز دوم:", bg=BG_COLOR, fg=TEXT_COLOR, font=FONT).grid(row=3, column=0, padx=10,
                                                                                             pady=5, sticky="e")
        self.second_password_entry = tk.Entry(payment_frame, font=FONT, show="*")
        self.second_password_entry.grid(row=3, column=1, padx=10, pady=5, sticky="ew")

        payment_frame.grid_columnconfigure(1, weight=1)


        tk.Button(self.master, text="پرداخت نهایی", command=self.process_payment, bg="lightgreen", fg="black",
                  font=("Vazirmatn", 14), width=25, height=2).pack(pady=20)
        tk.Button(self.master, text="بازگشت به سبد خرید", command=self.show_shopping_cart, bg="gray", fg="white",
                  font=("Vazirmatn", 14), width=25, height=1).pack(pady=10)

    def process_payment(self):
        card_number = self.card_number_entry.get().strip()
        cvv2 = self.cvv2_entry.get().strip()
        exp_month_shamsi_str = self.exp_month_entry.get().strip()
        exp_year_shamsi_str = self.exp_year_entry.get().strip()
        second_password = self.second_password_entry.get().strip()

        if not all([card_number, cvv2, exp_month_shamsi_str, exp_year_shamsi_str, second_password]):
            messagebox.showerror("خطا", "لطفاً تمام فیلدهای پرداخت را پر کنید.", parent=self.master)
            return


        if not (card_number.isdigit() and len(card_number) in [16]):  # Common card lengths
            messagebox.showerror("خطا", "شماره کارت نامعتبر است.", parent=self.master)
            return
        if not (cvv2.isdigit() and len(cvv2) in [3, 4]):
            messagebox.showerror("خطا", "CVV2 نامعتبر است.", parent=self.master)
            return

        try:
            exp_month_shamsi = int(exp_month_shamsi_str)
            exp_year_shamsi_2digit = int(exp_year_shamsi_str)

            if not (1 <= exp_month_shamsi <= 12):
                messagebox.showerror("خطا", "ماه انقضا شمسی نامعتبر است (1 تا 12).", parent=self.master)
                return

            current_shamsi_year_full = jdatetime.date.today().year

            if exp_year_shamsi_2digit < 100:
                exp_year_shamsi_full = 1400 + exp_year_shamsi_2digit
                if exp_year_shamsi_full < current_shamsi_year_full - 50:
                    exp_year_shamsi_full += 100
                elif exp_year_shamsi_full > current_shamsi_year_full + 50:
                    exp_year_shamsi_full -= 100
            else:
                exp_year_shamsi_full = exp_year_shamsi_2digit


            today_shamsi = jdatetime.date.today()
            expiry_shamsi_date = jdatetime.date(exp_year_shamsi_full, exp_month_shamsi,
                                                1)

            if expiry_shamsi_date < today_shamsi.replace(day=1):
                messagebox.showerror("خطا", "تاریخ انقضا شمسی منقضی شده است.", parent=self.master)
                return

        except ValueError:
            messagebox.showerror("خطا", "تاریخ انقضا شمسی نامعتبر است (فرمت MM/YY).", parent=self.master)
            return

        messagebox.showinfo("پرداخت موفق", "پرداخت شما با موفقیت انجام شد!", parent=self.master)


        self.record_order_and_clear_cart()
        self.show_products_for_user()

    def record_order_and_clear_cart(self):
        if not self.current_user or not self.cart_items:
            return

        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            order_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            items_to_process = list(self.cart_items.items())

            for product_id, quantity in items_to_process:
                c.execute("SELECT name, price, stock FROM products WHERE id = ?", (product_id,))
                product_info = c.fetchone()
                if product_info:
                    prod_name, prod_price, current_stock = product_info
                    if quantity > current_stock:
                        messagebox.showwarning("هشدار",
                                               f"موجودی '{prod_name}' کافی نیست. فقط {current_stock} عدد سفارش داده شد.",
                                               parent=self.master)
                        quantity = current_stock
                        if quantity == 0:
                            if product_id in self.cart_items:
                                del self.cart_items[product_id]
                            continue

                    item_total_price = prod_price * quantity
                    c.execute(
                        "INSERT INTO orders (user_id, product_id, product_name, quantity, total_price, order_date) VALUES (?, ?, ?, ?, ?, ?)",
                        (self.current_user['id'], product_id, prod_name, quantity, item_total_price, order_date))
                    # Update product stock
                    c.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (quantity, product_id))

            c.execute("DELETE FROM cart WHERE user_id = ?", (self.current_user['id'],))

            conn.commit()
            self.cart_items = {}
        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در ثبت سفارش و پاکسازی سبد خرید: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()

    def show_user_orders(self):
        self.clear_frame()
        self.master.title("سفارشات من")

        tk.Label(self.master, text="سفارشات من", bg=BG_COLOR, fg="gold", font=("Vazirmatn", 16, "bold")).pack(pady=10)
        tk.Button(self.master, text="بازگشت به داشبورد", command=self.show_user_dashboard, bg=BUTTON_BG, fg=BUTTON_FG,
                  font=FONT).pack(pady=10)

        self.my_orders_list_text = scrolledtext.ScrolledText(self.master, width=80, height=20, font=FONT, bg="#1f2d40",
                                                             fg=TEXT_COLOR, insertbackground=TEXT_COLOR)
        self.my_orders_list_text.pack(pady=10)
        self.my_orders_list_text.config(state=tk.DISABLED)

        self.load_user_orders()

    def load_user_orders(self):
        self.my_orders_list_text.config(state=tk.NORMAL)
        self.my_orders_list_text.delete(1.0, tk.END)
        conn = None
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute(
                "SELECT id, product_name, quantity, total_price, order_date FROM orders WHERE user_id = ? ORDER BY order_date DESC",
                (self.current_user['id'],))
            orders = c.fetchall()

            if orders:
                self.my_orders_list_text.insert(tk.END,
                                                "ID | نام محصول         | تعداد | مجموع قیمت (تومان) | تاریخ سفارش\n")
                self.my_orders_list_text.insert(tk.END,
                                                "--------------------------------------------------------------------------------------\n")
                for order in orders:
                    self.my_orders_list_text.insert(tk.END,
                                                    f"{order[0]:<3} | {order[1]:<17} | {order[2]:<5} | {order[3]:<18.0f} | {order[4]}\n")
            else:
                self.my_orders_list_text.insert(tk.END, "شما هیچ سفارشی ثبت نکرده‌اید.\n")
        except sqlite3.Error as e:
            messagebox.showerror("خطای پایگاه داده", f"خطا در بارگذاری سفارشات: {e}", parent=self.master)
        finally:
            if conn:
                conn.close()
        self.my_orders_list_text.config(state=tk.DISABLED)

    def logout(self):
        self.current_user = None
        self.cart_items = {}  # Clear in-memory cart on logout
        messagebox.showinfo("خروج", "شما با موفقیت خارج شدید.", parent=self.master)
        self.create_main_screen_widgets() 


if __name__ == "__main__":
    root = tk.Tk()
    app = MetanoiaStoreApp(root)
    root.mainloop()