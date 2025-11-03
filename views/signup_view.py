from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QComboBox, QPushButton, QMessageBox
from PyQt6.QtCore import pyqtSignal

class SignupView(QWidget):
    signup_attempted = pyqtSignal(str, str, str)  # username, password, role

    def __init__(self):
        super().__init__()
        self.setWindowTitle("SmartCRM - Sign Up")
        self.setGeometry(300, 300, 300, 250)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        self.username_label = QLabel("Username:")
        self.username_input = QLineEdit()
        self.password_label = QLabel("Password:")
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.role_label = QLabel("Role:")
        self.role_combo = QComboBox()
        self.role_combo.addItems(["Admin", "Salesperson", "Viewer"])

        self.signup_button = QPushButton("Sign Up")
        self.signup_button.clicked.connect(self.attempt_signup)

        layout.addWidget(self.username_label)
        layout.addWidget(self.username_input)
        layout.addWidget(self.password_label)
        layout.addWidget(self.password_input)
        layout.addWidget(self.role_label)
        layout.addWidget(self.role_combo)
        layout.addWidget(self.signup_button)

        self.setLayout(layout)

    def attempt_signup(self):
        username = self.username_input.text()
        password = self.password_input.text()
        role = self.role_combo.currentText()
        if username and password:
            self.signup_attempted.emit(username, password, role)
        else:
            QMessageBox.warning(self, "Input Error", "Please enter both username and password.")

    def show_message(self, message):
        QMessageBox.information(self, "Sign Up", message)
