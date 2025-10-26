import psycopg2

conn = psycopg2.connect(
    host="localhost",
    database="Doctor",
    port=5432,
    user="postgres",
    password="Fara2010*"
)

cursor = conn.cursor()



class User:
    def __init__(self, username, password, created_at):
        self.username = username
        self.password = password
        self.created_at = created_at

    def save(self, user_id):
        cursor.execute('insert into users(telegram_id, username, password, created_at) values (%s, %s, %s, %s)',
                (str(user_id), self.username, self.password, self.created_at))
        conn.commit()

    @staticmethod
    def get_all(username, password):
        cursor.execute('select * from users where username=%s and password=%s', (username, password))
        return cursor.fetchone()

    @staticmethod
    def get_id(tg_id):
        cursor.execute('select * from users where telegram_id=%s', (str(tg_id),))
        return cursor.fetchone()


class Products:

    @staticmethod
    def get_all():
        cursor.execute('select * from products')
        return cursor.fetchall()

    @staticmethod
    def update1(name, description, product_id):
        cursor.execute('update products set name=%s, description=%s where id=%s',
                       (name, description, product_id))
        conn.commit()

    @staticmethod
    def update2(name, price, quantity, product_id):
        cursor.execute('update products set name=%s, price=%s, quantity=%s where id=%s',
                       (name, price, quantity, product_id))
        conn.commit()

    @staticmethod
    def delete(product_id):
        cursor.execute('delete from products where id=%s', (product_id,))
        conn.commit()

    @staticmethod
    def get_name(product_id):
        cursor.execute('select name from products where id=%s', (product_id,))
        result = cursor.fetchone()
        return result[0] if result else None


class Carts:

    @staticmethod
    def get_all():
        cursor.execute('select * from carts')
        return cursor.fetchall()

    @staticmethod
    def get_user_cart(user_id):
        cursor.execute('select user_id, product_id, quantity, created_at from carts where user_id=%s', (user_id,))
        return cursor.fetchall()

    @staticmethod
    def insert(user_id, product_id, quantity, created_at):
        cursor.execute('insert into carts(user_id, product_id, quantity, created_at) values (%s, %s, %s, %s)',
                       (user_id, product_id, quantity, created_at))
        conn.commit()

    @staticmethod
    def delete(user_id, product_id):
        cursor.execute('delete from carts where user_id=%s and product_id=%s', (user_id, product_id))
        conn.commit()
