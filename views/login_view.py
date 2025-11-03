from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from PyQt6.QtCore import pyqtSignal

class LoginView(QWidget):
    login_attempted = pyqtSignal(str, str)  # username, password
    signup_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("SmartCRM - Login")
        self.setGeometry(300, 300, 300, 200)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        self.username_label = QLabel("Username:")
        self.username_input = QLineEdit()
        self.password_label = QLabel("Password:")
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.login_button = QPushButton("Login")
        self.login_button.clicked.connect(self.attempt_login)

        self.signup_link = QPushButton("Don't have an account? Sign Up")
        self.signup_link.setStyleSheet("QPushButton { text-decoration: underline; color: blue; border: none; background: none; }")
        self.signup_link.clicked.connect(self.request_signup)

        layout.addWidget(self.username_label)
        layout.addWidget(self.username_input)
        layout.addWidget(self.password_label)
        layout.addWidget(self.password_input)
        layout.addWidget(self.login_button)
        layout.addWidget(self.signup_link)

        self.setLayout(layout)

    def attempt_login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        if username and password:
            self.login_attempted.emit(username, password)
        else:
            QMessageBox.warning(self, "Input Error", "Please enter both username and password.")

    def show_error(self, message):
        QMessageBox.warning(self, "Login Failed", message)

    def request_signup(self):
        self.signup_requested.emit()
