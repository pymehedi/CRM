import sqlite3
import os

class Database:
    def __init__(self, db_path='smartcrm.db'):
        self.db_path = db_path
        self.connection = None
        self.initialize_database()

    def connect(self):
        self.connection = sqlite3.connect(self.db_path)
        return self.connection

    def close(self):
        if self.connection:
            self.connection.close()

    def initialize_database(self):
        conn = self.connect()
        cursor = conn.cursor()

        # Create users table if not exists
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL
            )
        ''')

        # Insert default users if table is empty
        cursor.execute('SELECT COUNT(*) FROM users')
        if cursor.fetchone()[0] == 0:
            import hashlib
            admin_hash = hashlib.sha256('admin123'.encode()).hexdigest()
            salesperson_hash = hashlib.sha256('sales123'.encode()).hexdigest()
            viewer_hash = hashlib.sha256('viewer123'.encode()).hexdigest()
            cursor.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)', ('admin', admin_hash, 'Admin'))
            cursor.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)', ('salesperson', salesperson_hash, 'Salesperson'))
            cursor.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)', ('viewer', viewer_hash, 'Viewer'))

        # Create customers table if not exists
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT,
                company TEXT,
                address TEXT,
                notes TEXT,
                tags TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create activity_logs table if not exists
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER,
                user_id INTEGER,
                action TEXT NOT NULL,
                details TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers (id),
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')

        # Create attachments table if not exists
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attachments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER,
                filename TEXT NOT NULL,
                filepath TEXT NOT NULL,
                uploaded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers (id)
            )
        ''')

        # Add tags column to existing customers table if not exists
        try:
            cursor.execute('ALTER TABLE customers ADD COLUMN tags TEXT')
        except sqlite3.OperationalError:
            pass  # Column already exists

        conn.commit()
        self.close()
