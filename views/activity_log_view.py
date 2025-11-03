from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QHeaderView
from models.activity_log import ActivityLog

class ActivityLogView(QDialog):
    def __init__(self, customer_id, customer_name):
        super().__init__()
        self.customer_id = customer_id
        self.setWindowTitle(f"Activity Log for {customer_name}")
        self.setGeometry(300, 300, 600, 400)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Action", "Details", "User ID", "Timestamp"])
        header = self.table.horizontalHeader()
        if header:
            header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.load_logs()

    def load_logs(self):
        logs = ActivityLog.get_logs_for_customer(self.customer_id)
        self.table.setRowCount(len(logs))
        for row, log in enumerate(logs):
            self.table.setItem(row, 0, QTableWidgetItem(log.action))
            self.table.setItem(row, 1, QTableWidgetItem(log.details or ""))
            self.table.setItem(row, 2, QTableWidgetItem(str(log.user_id)))
            self.table.setItem(row, 3, QTableWidgetItem(str(log.timestamp)))
