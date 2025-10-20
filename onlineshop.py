import psycopg2

class Database:
    def __init__(self, dbname, user, password='123', host='localhost', port=5432):
        self.conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port
        )
        self.cur = self.conn.cursor()
    # def create_default_data(self):
    #     # Default foydalanuvchilar
    #     users = [
    #         ('Admin', '+998901112233', 'admin@gmail.com', '123'),
    #         ('Ali Valiyev', '+998909998877', 'ali@gmail.com', '123'),
    #     ]
    #     for full_name, phone, email, password in users:
    #         self.cur.execute("SELECT * FROM users WHERE email=%s", (email,))
    #         if not self.cur.fetchone():
    #             self.cur.execute("""
    #                 INSERT INTO users(full_name, phone, email, password)
    #                 VALUES (%s, %s, %s, %s)
    #             """, (full_name, phone, email, password))
    #             self.conn.commit()
    #             # Savatcha yaratamiz
    #             self.cur.execute("SELECT id FROM users WHERE email=%s", (email,))
    #             user_id = self.cur.fetchone()[0]
    #             self.cur.execute("INSERT INTO carts(user_id) VALUES(%s)", (user_id,))
    #             self.conn.commit()

        # Default kategoriyalar  # # #
        categories = ['Telefonlar', 'Noutbuklar']
        for cat in categories:
            self.cur.execute("SELECT * FROM categories WHERE name=%s", (cat,))
            if not self.cur.fetchone():
                self.cur.execute("INSERT INTO categories(name) VALUES (%s)", (cat,))
                self.conn.commit()

        # Default mahsulotlar
        products = [
            ('iPhone 13', 'Yangi iPhone 13 Pro', 12000000, 1),
            ('Samsung Galaxy S23', 'Flagman telefon', 11000000, 1),
            ('Redmi Note 12', 'Budjet uchun telefon', 3500000, 1),
            ('Asus TUF F15', 'O‘yin uchun noutbuk', 14500000, 2),
            ('MacBook Air M2', 'Engil va kuchli noutbuk', 17000000, 2),
            ('HP Victus', 'O‘yinchi uchun HP', 13000000, 2),
            ('Lenovo ThinkPad', 'Ofis uchun ideal', 9000000, 2),
            ('Realme 10', 'Yaxshi kamera va arzon narx', 2800000, 1)
        ]
        for name, desc, price, cat_id in products:
            self.cur.execute("SELECT * FROM products WHERE name=%s", (name,))
            if not self.cur.fetchone():
                self.cur.execute("""
                    INSERT INTO products(name, description, price, category_id)
                    VALUES (%s, %s, %s, %s)
                """, (name, desc, price, cat_id))
                self.conn.commit()

        print(" Default ma'lumotlar bazaga qo‘shildi.")


    # ========== USER METHODS ==========
    def register_user(self, full_name, phone, email, password):
        self.cur.execute("SELECT * FROM users WHERE email=%s OR phone=%s", (email, phone))
        if self.cur.fetchone():
            print(" Bunday foydalanuvchi mavjud!")
            return False
        self.cur.execute("""
            INSERT INTO users(full_name, phone, email, password)
            VALUES (%s, %s, %s, %s) RETURNING id
        """, (full_name, phone, email, password))
        user_id = self.cur.fetchone()[0]
        self.conn.commit()
        # Savatcha yaratish
        self.cur.execute("INSERT INTO carts(user_id) VALUES(%s)", (user_id,))
        self.conn.commit()
        print("=== Ro'yxatdan o'tish muvaffaqiyatli! Endi login qiling.")
        return True

    def login_user(self, email, password):
        self.cur.execute("SELECT id, full_name FROM users WHERE email=%s AND password=%s", (email, password))
        user = self.cur.fetchone()
        if user:
            print(f" Xush kelibsiz, {user[1]}!")
            return user[0]
        else:
            print(" Email yoki parol xato!")
            return None

    # ========== PRODUCT METHODS ==========
    def show_products(self):
        self.cur.execute("SELECT id, name, price FROM products")
        products = self.cur.fetchall()
        if not products:
            print(" Mahsulotlar mavjud emas.")
            return
        print("\n=== Mahsulotlar ro‘yxati ===")
        for p in products:
            print(f"{p[0]}. {p[1]} — {p[2]} so‘m")

    # ========== CART METHODS ==========
    def get_cart_id(self, user_id):
        self.cur.execute("SELECT id FROM carts WHERE user_id=%s", (user_id,))
        cart = self.cur.fetchone()
        return cart[0] if cart else None

    def add_to_cart(self, user_id, product_id, quantity=1):
        cart_id = self.get_cart_id(user_id)
        if not cart_id:
            print(" Savatcha topilmadi.")
            return

        # Mahsulot mavjudligini tekshiramiz
        self.cur.execute("SELECT id FROM products WHERE id=%s", (product_id,))
        if not self.cur.fetchone():
            print(" Mahsulot topilmadi.")
            return

        # Agar mahsulot allaqachon savatchada bo‘lsa — miqdorini oshiramiz
        self.cur.execute("SELECT id, quantity FROM cart_items WHERE cart_id=%s AND product_id=%s",
                         (cart_id, product_id))
        item = self.cur.fetchone()
        if item:
            new_qty = item[1] + quantity
            self.cur.execute("UPDATE cart_items SET quantity=%s WHERE id=%s", (new_qty, item[0]))
        else:
            self.cur.execute("""
                INSERT INTO cart_items(cart_id, product_id, quantity)
                VALUES (%s, %s, %s)
            """, (cart_id, product_id, quantity))
        self.conn.commit()
        print(" Mahsulot savatchaga qo‘shildi!")

    def view_cart(self, user_id):
        cart_id = self.get_cart_id(user_id)
        self.cur.execute("""
            SELECT p.name, p.price, ci.quantity
            FROM cart_items ci
            JOIN products p ON ci.product_id = p.id
            WHERE ci.cart_id = %s
        """, (cart_id,))
        items = self.cur.fetchall()
        if not items:
            print(" Savatcha bo‘sh.")
            return
        print("\n=== Savatchangiz ===")
        total = 0
        for name, price, qty in items:
            print(f"{name} === {qty} x {price} so‘m")
            total += qty * price
        print(f"Jami: {total} so‘m")

    def close(self):
        self.cur.close()
        self.conn.close()


# =================== TERMINAL LOGIKA ===================

def main():
    db = Database(dbname='onlineshop', user='postgres', password='123')

    while True:
        print("\n1. Login\n2. Ro‘yxatdan o‘tish\n0. Chiqish")
        tanlov = input("Tanlov: ")

        if tanlov == '1':
            email = input("Email: ")
            password = input("Parol: ")
            user_id = db.login_user(email, password)
            if user_id:
                while True:
                    print("\n1. Mahsulotlarni ko‘rish\n2. Savatcham\n3. Savatchaga qo‘shish\n0. Chiqish")
                    ichki = input("Tanlov: ")
                    if ichki == '1':
                        db.show_products()
                    elif ichki == '2':
                        db.view_cart(user_id)
                    elif ichki == '3':
                        pid = int(input("Mahsulot ID sini kiriting: "))
                        db.add_to_cart(user_id, pid)
                    elif ichki == '0':
                        break
        elif tanlov == '2':
            name = input("To‘liq ism: ")
            phone = input("Telefon: ")
            email = input("Email: ")
            password = input("Parol: ")
            db.register_user(name, phone, email, password)
        elif tanlov == '0':
            print("Dastur tugadi.")
            db.close()
            break


if __name__ == '__main__':
    main()


