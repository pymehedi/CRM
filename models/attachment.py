import sqlite3
import os
from database.database import Database

class Attachment:
    def __init__(self, id=None, customer_id=None, filename=None, filepath=None, uploaded_at=None):
        self.id = id
        self.customer_id = customer_id
        self.filename = filename
        self.filepath = filepath
        self.uploaded_at = uploaded_at

    @staticmethod
    def add_attachment(customer_id, filename, filepath):
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO attachments (customer_id, filename, filepath) VALUES (?, ?, ?)',
                       (customer_id, filename, filepath))
        conn.commit()
        db.close()

    @staticmethod
    def get_attachments_for_customer(customer_id):
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT id, customer_id, filename, filepath, uploaded_at FROM attachments WHERE customer_id = ? ORDER BY uploaded_at DESC', (customer_id,))
        attachments = [Attachment(id=row[0], customer_id=row[1], filename=row[2], filepath=row[3], uploaded_at=row[4]) for row in cursor.fetchall()]
        db.close()
        return attachments

    @staticmethod
    def delete_attachment(attachment_id):
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT filepath FROM attachments WHERE id = ?', (attachment_id,))
        row = cursor.fetchone()
        if row:
            filepath = row[0]
            if os.path.exists(filepath):
                os.remove(filepath)
        cursor.execute('DELETE FROM attachments WHERE id = ?', (attachment_id,))
        conn.commit()
        db.close()

    @staticmethod
    def delete_attachments_for_customer(customer_id):
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT filepath FROM attachments WHERE customer_id = ?', (customer_id,))
        rows = cursor.fetchall()
        for row in rows:
            filepath = row[0]
            if os.path.exists(filepath):
                os.remove(filepath)
        cursor.execute('DELETE FROM attachments WHERE customer_id = ?', (customer_id,))
        conn.commit()
        db.close()

    @staticmethod
    def create(customer_id, filename, filepath):
        Attachment.add_attachment(customer_id, filename, filepath)
