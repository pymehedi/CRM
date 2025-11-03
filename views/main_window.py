from PyQt6.QtWidgets import QMainWindow, QLabel, QVBoxLayout, QWidget, QPushButton
from PyQt6.QtCore import pyqtSignal
from controllers.customer_controller import CustomerController

class MainWindow(QMainWindow):
    logout_requested = pyqtSignal()

    def __init__(self, user):
        super().__init__()
        self.user = user
        self.customer_controller = CustomerController(self)
        self.setWindowTitle("SmartCRM - Main Window")
        self.setGeometry(300, 300, 600, 400)
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        welcome_label = QLabel(f"Welcome to SmartCRM, {self.user.username} ({self.user.role})!")
        layout.addWidget(welcome_label)

        # Customer Management Button
        customer_button = QPushButton("Manage Customers")
        customer_button.clicked.connect(self.customer_controller.show_customer_management)
        layout.addWidget(customer_button)

        logout_button = QPushButton("Logout")
        logout_button.clicked.connect(self.request_logout)
        layout.addWidget(logout_button)

    def request_logout(self):
        self.logout_requested.emit()
        self.close()
