import sqlite3
from database.database import Database

class Customer:
    def __init__(self, id=None, name=None, email=None, phone=None, company=None, address=None, notes=None, tags=None, created_at=None, updated_at=None):
        self.id = id
        self.name = name
        self.email = email
        self.phone = phone
        self.company = company
        self.address = address
        self.notes = notes
        self.tags = tags
        self.created_at = created_at
        self.updated_at = updated_at

    @staticmethod
    def get_all(sort_by='name', limit=None, offset=0):
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        order_by = {
            'name': 'name',
            'company': 'company IS NULL, company',
            'created_at': 'created_at',
            'updated_at': 'updated_at'
        }.get(sort_by, 'name')
        query = f'SELECT id, name, email, phone, company, address, notes, tags, created_at, updated_at FROM customers ORDER BY {order_by}'
        if limit:
            query += f' LIMIT {limit} OFFSET {offset}'
        cursor.execute(query)
        customers = [Customer(id=row[0], name=row[1], email=row[2], phone=row[3], company=row[4], address=row[5], notes=row[6], tags=row[7], created_at=row[8], updated_at=row[9]) for row in cursor.fetchall()]
        db.close()
        return customers

    @staticmethod
    def search(query, sort_by='name', limit=None, offset=0):
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        search_pattern = f'%{query}%'
        order_by = {
            'name': 'name',
            'company': 'company IS NULL, company',
            'created_at': 'created_at',
            'updated_at': 'updated_at'
        }.get(sort_by, 'name')
        query_sql = f'SELECT id, name, email, phone, company, address, notes, tags, created_at, updated_at FROM customers WHERE name LIKE ? OR email LIKE ? OR phone LIKE ? OR tags LIKE ? ORDER BY {order_by}'
        params = (search_pattern, search_pattern, search_pattern, search_pattern)
        if limit:
            query_sql += f' LIMIT {limit} OFFSET {offset}'
        cursor.execute(query_sql, params)
        customers = [Customer(id=row[0], name=row[1], email=row[2], phone=row[3], company=row[4], address=row[5], notes=row[6], tags=row[7], created_at=row[8], updated_at=row[9]) for row in cursor.fetchall()]
        db.close()
        return customers

    @staticmethod
    def get_by_id(customer_id):
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT id, name, email, phone, company, address, notes, tags, created_at, updated_at FROM customers WHERE id = ?', (customer_id,))
        row = cursor.fetchone()
        db.close()
        if row:
            return Customer(id=row[0], name=row[1], email=row[2], phone=row[3], company=row[4], address=row[5], notes=row[6], tags=row[7], created_at=row[8], updated_at=row[9])
        return None

    @staticmethod
    def create(name, email, phone=None, company=None, address=None, notes=None, tags=None):
        if not name or not email:
            return False
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        try:
            cursor.execute('INSERT INTO customers (name, email, phone, company, address, notes, tags) VALUES (?, ?, ?, ?, ?, ?, ?)',
                           (name, email, phone, company, address, notes, tags))
            conn.commit()
            db.close()
            return True
        except sqlite3.IntegrityError:
            db.close()
            return False  # Email already exists

    @staticmethod
    def update(customer_id, name, email, phone=None, company=None, address=None, notes=None, tags=None):
        if not name or not email:
            return False
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        try:
            cursor.execute('UPDATE customers SET name = ?, email = ?, phone = ?, company = ?, address = ?, notes = ?, tags = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
                           (name, email, phone, company, address, notes, tags, customer_id))
            conn.commit()
            db.close()
            return cursor.rowcount > 0
        except sqlite3.IntegrityError:
            db.close()
            return False  # Email already exists

    @staticmethod
    def delete(customer_id):
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM customers WHERE id = ?', (customer_id,))
        conn.commit()
        deleted = cursor.rowcount > 0
        db.close()
        return deleted
