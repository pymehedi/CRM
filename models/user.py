import hashlib
import sqlite3
from database.database import Database

class User:
    def __init__(self, id=None, username=None, password_hash=None, role=None):
        self.id = id
        self.username = username
        self.password_hash = password_hash
        self.role = role

    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def authenticate(username, password):
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT id, username, password_hash, role FROM users WHERE username = ?', (username,))
        user_data = cursor.fetchone()
        db.close()
        if user_data and user_data[2] == User.hash_password(password):
            return User(id=user_data[0], username=user_data[1], password_hash=user_data[2], role=user_data[3])
        return None

    @staticmethod
    def get_all_users():
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT id, username, password_hash, role FROM users')
        users = [User(id=row[0], username=row[1], password_hash=row[2], role=row[3]) for row in cursor.fetchall()]
        db.close()
        return users

    @staticmethod
    def create_user(username, password, role):
        if not username or not password or not role:
            return False
        if role not in ['Admin', 'Salesperson', 'Viewer']:
            return False
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        try:
            cursor.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
                           (username, User.hash_password(password), role))
            conn.commit()
            db.close()
            return True
        except sqlite3.IntegrityError:
            db.close()
            return False  # Username already exists
