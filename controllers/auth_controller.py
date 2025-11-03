from models.user import User
from views.signup_view import SignupView
from views.main_window import MainWindow

class AuthController:
    def __init__(self, login_view):
        self.login_view = login_view
        self.signup_view = None
        self.main_window = None
        self.current_user = None
        self.login_view.login_attempted.connect(self.handle_login)
        self.login_view.signup_requested.connect(self.show_signup)

    def handle_login(self, username, password):
        user = User.authenticate(username, password)
        if user:
            self.current_user = user
            self.show_main_window()
        else:
            self.login_view.show_error("Invalid username or password.")

    def show_main_window(self):
        if not self.main_window:
            self.main_window = MainWindow(self.current_user)
            self.main_window.logout_requested.connect(self.logout)
        self.main_window.show()
        self.login_view.hide()

    def show_signup(self):
        if not self.signup_view:
            self.signup_view = SignupView()
            self.signup_view.signup_attempted.connect(self.handle_signup)
        self.signup_view.show()

    def handle_signup(self, username, password, role):
        if User.create_user(username, password, role):
            self.signup_view.show_message("Account created successfully! You can now log in.")
            self.signup_view.close()
        else:
            self.signup_view.show_message("Failed to create account. Username may already exist or invalid input.")

    def logout(self):
        self.current_user = None
        if self.main_window:
            self.main_window.close()
            self.main_window = None
        self.login_view.show()
