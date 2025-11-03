import sys
from PyQt6.QtWidgets import QApplication
from database.database import Database
from views.login_view import LoginView
from controllers.auth_controller import AuthController

def main():
    app = QApplication(sys.argv)

    # Initialize database
    db = Database()

    # Create login view
    login_view = LoginView()

    # Create auth controller
    auth_controller = AuthController(login_view)

    # Show login view
    login_view.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
