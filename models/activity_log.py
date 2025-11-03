import sqlite3
from database.database import Database

class ActivityLog:
    def __init__(self, id=None, customer_id=None, user_id=None, action=None, details=None, timestamp=None):
        self.id = id
        self.customer_id = customer_id
        self.user_id = user_id
        self.action = action
        self.details = details
        self.timestamp = timestamp

    @staticmethod
    def log_action(customer_id, user_id, action, details=None):
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO activity_logs (customer_id, user_id, action, details) VALUES (?, ?, ?, ?)',
                       (customer_id, user_id, action, details))
        conn.commit()
        db.close()

    @staticmethod
    def get_logs_for_customer(customer_id):
        db = Database()
        conn = db.connect()
        cursor = conn.cursor()
        cursor.execute('SELECT id, customer_id, user_id, action, details, timestamp FROM activity_logs WHERE customer_id = ? ORDER BY timestamp DESC', (customer_id,))
        logs = [ActivityLog(id=row[0], customer_id=row[1], user_id=row[2], action=row[3], details=row[4], timestamp=row[5]) for row in cursor.fetchall()]
        db.close()
        return logs
