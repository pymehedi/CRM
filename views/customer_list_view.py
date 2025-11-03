from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QComboBox, QSpinBox
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QIcon
import csv
import os
from models.attachment import Attachment

class CustomerListView(QWidget):
    add_customer_requested = pyqtSignal()
    edit_customer_requested = pyqtSignal(int)  # customer_id
    delete_customer_requested = pyqtSignal(int)  # customer_id
    view_details_requested = pyqtSignal(int)  # customer_id
    view_activity_log_requested = pyqtSignal(int)  # customer_id
    sort_requested = pyqtSignal(str)  # sort_by
    search_requested = pyqtSignal(str, str)  # query, sort_by

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Customer Management")
        self.setGeometry(200, 200, 1000, 600)
        self.customers = []
        self.current_sort = 'name'
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Search bar
        search_layout = QHBoxLayout()
        self.search_label = QLabel("Search:")
        self.search_input = QLineEdit()
        self.search_input.textChanged.connect(self.filter_customers)
        search_layout.addWidget(self.search_label)
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)

        # Buttons
        button_layout = QHBoxLayout()
        self.add_button = QPushButton("Add Customer")
        self.add_button.clicked.connect(self.request_add_customer)
        self.edit_button = QPushButton("Edit Customer")
        self.edit_button.clicked.connect(self.request_edit_customer)
        self.delete_button = QPushButton("Delete Customer")
        self.delete_button.clicked.connect(self.request_delete_customer)
        self.view_log_button = QPushButton("View Activity Log")
        self.view_log_button.clicked.connect(self.request_view_activity_log)
        self.export_button = QPushButton("Export to CSV")
        self.export_button.clicked.connect(self.export_to_csv)

        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.edit_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addWidget(self.view_log_button)
        button_layout.addWidget(self.export_button)
        layout.addLayout(button_layout)

        # Sort and pagination
        sort_layout = QHBoxLayout()
        self.sort_label = QLabel("Sort by:")
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["Name", "Company", "Created Date", "Updated Date"])
        self.sort_combo.currentTextChanged.connect(self.sort_customers)
        sort_layout.addWidget(self.sort_label)
        sort_layout.addWidget(self.sort_combo)
        layout.addLayout(sort_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Email", "Phone", "Company", "Address", "Notes", "Tags", "Attachments"])
        header = self.table.horizontalHeader()
        if header:
            header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.doubleClicked.connect(self.view_customer_details)
        layout.addWidget(self.table)

        self.setLayout(layout)

    def set_customers(self, customers):
        self.customers = customers
        self.populate_table()

    def populate_table(self):
        self.table.setRowCount(len(self.customers))
        for row, customer in enumerate(self.customers):
            self.table.setItem(row, 0, QTableWidgetItem(str(customer.id)))
            self.table.setItem(row, 1, QTableWidgetItem(customer.name))
            self.table.setItem(row, 2, QTableWidgetItem(customer.email))
            self.table.setItem(row, 3, QTableWidgetItem(customer.phone or ""))
            self.table.setItem(row, 4, QTableWidgetItem(customer.company or ""))
            self.table.setItem(row, 5, QTableWidgetItem(customer.address or ""))
            self.table.setItem(row, 6, QTableWidgetItem(customer.notes or ""))
            self.table.setItem(row, 7, QTableWidgetItem(customer.tags or ""))

            # Attachments column
            attachments = Attachment.get_attachments_for_customer(customer.id)
            attachment_count = len(attachments)
            attachment_button = QPushButton(f"📎 ({attachment_count})")
            attachment_button.clicked.connect(lambda: self.view_attachments(customer.id, customer.name))
            self.table.setCellWidget(row, 8, attachment_button)

    def sort_customers(self):
        sort_text = self.sort_combo.currentText()
        sort_map = {
            "Name": "name",
            "Company": "company",
            "Created Date": "created_at",
            "Updated Date": "updated_at"
        }
        self.current_sort = sort_map.get(sort_text, "name")
        self.sort_requested.emit(self.current_sort)

    def filter_customers(self):
        query = self.search_input.text().strip()
        self.search_requested.emit(query, self.current_sort)

    def request_add_customer(self):
        self.add_customer_requested.emit()

    def request_edit_customer(self):
        selection_model = self.table.selectionModel()
        if not selection_model:
            QMessageBox.warning(self, "Selection Error", "Please select a customer to edit.")
            return
        selected_rows = selection_model.selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Selection Error", "Please select a customer to edit.")
            return
        item = self.table.item(selected_rows[0].row(), 0)
        if item:
            customer_id = int(item.text())
            self.edit_customer_requested.emit(customer_id)

    def request_delete_customer(self):
        selection_model = self.table.selectionModel()
        if not selection_model:
            QMessageBox.warning(self, "Selection Error", "Please select a customer to delete.")
            return
        selected_rows = selection_model.selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Selection Error", "Please select a customer to delete.")
            return
        item = self.table.item(selected_rows[0].row(), 0)
        if item:
            customer_id = int(item.text())
            reply = QMessageBox.question(self, "Confirm Delete", "Are you sure you want to delete this customer?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                self.delete_customer_requested.emit(customer_id)

    def view_customer_details(self):
        selection_model = self.table.selectionModel()
        if not selection_model:
            return
        selected_rows = selection_model.selectedRows()
        if selected_rows:
            item = self.table.item(selected_rows[0].row(), 0)
            if item:
                customer_id = int(item.text())
                self.view_details_requested.emit(customer_id)

    def request_view_activity_log(self):
        selection_model = self.table.selectionModel()
        if not selection_model:
            QMessageBox.warning(self, "Selection Error", "Please select a customer to view activity log.")
            return
        selected_rows = selection_model.selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Selection Error", "Please select a customer to view activity log.")
            return
        item = self.table.item(selected_rows[0].row(), 0)
        if item:
            customer_id = int(item.text())
            self.view_activity_log_requested.emit(customer_id)

    def view_attachments(self, customer_id, customer_name):
        attachments = Attachment.get_attachments_for_customer(customer_id)
        if not attachments:
            QMessageBox.information(self, "Attachments", f"No attachments found for {customer_name}.")
            return

        # Create a simple dialog to list attachments
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QListWidget, QListWidgetItem, QPushButton, QHBoxLayout
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Attachments for {customer_name}")
        dialog.setGeometry(300, 300, 400, 300)

        layout = QVBoxLayout()

        list_widget = QListWidget()
        for att in attachments:
            item = QListWidgetItem(f"{att.filename} - {att.uploaded_at}")
            item.setData(1, att.filepath)  # Store filepath
            list_widget.addItem(item)

        layout.addWidget(list_widget)

        button_layout = QHBoxLayout()
        view_button = QPushButton("View Selected")
        view_button.clicked.connect(lambda: self.view_selected_attachment(list_widget))
        close_button = QPushButton("Close")
        close_button.clicked.connect(dialog.accept)

        button_layout.addWidget(view_button)
        button_layout.addWidget(close_button)
        layout.addLayout(button_layout)

        dialog.setLayout(layout)
        dialog.exec()

    def view_selected_attachment(self, list_widget):
        current_item = list_widget.currentItem()
        if current_item:
            filepath = current_item.data(1)
            if not os.path.exists(filepath):
                QMessageBox.warning(self, "Error", f"File not found: {filepath}")
                return

            # Check if it's an image file
            image_extensions = ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.tif']
            if any(filepath.lower().endswith(ext) for ext in image_extensions):
                # Display image in a dialog
                from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout
                from PyQt6.QtGui import QPixmap
                from PyQt6.QtCore import Qt

                dialog = QDialog(self)
                dialog.setWindowTitle(f"Viewing: {os.path.basename(filepath)}")
                dialog.setGeometry(300, 300, 600, 400)

                layout = QVBoxLayout()

                pixmap = QPixmap(filepath)
                if pixmap.isNull():
                    QMessageBox.warning(self, "Error", "Could not load image.")
                    return

                label = QLabel()
                label.setPixmap(pixmap.scaled(550, 350, Qt.AspectRatioMode.KeepAspectRatio))
                layout.addWidget(label)

                button_layout = QHBoxLayout()
                close_button = QPushButton("Close")
                close_button.clicked.connect(dialog.accept)
                button_layout.addWidget(close_button)
                layout.addLayout(button_layout)

                dialog.setLayout(layout)
                dialog.exec()
            else:
                # For non-image files, try to open with default app
                try:
                    if os.name == 'nt':  # Windows
                        os.startfile(filepath)
                    else:  # Linux/Mac
                        import subprocess
                        subprocess.run(['xdg-open', filepath], check=True)
                except OSError as e:
                    # If no app associated, open the containing folder
                    if os.name == 'nt':
                        import subprocess
                        subprocess.run(['explorer', os.path.dirname(filepath)])
                    else:
                        QMessageBox.warning(self, "Error", f"Could not open file: {str(e)}")
                except Exception as e:
                    QMessageBox.warning(self, "Error", f"Could not open file: {str(e)}")

    def export_to_csv(self):
        if not self.customers:
            QMessageBox.information(self, "Export", "No customers to export.")
            return
        from PyQt6.QtWidgets import QFileDialog
        file_path, _ = QFileDialog.getSaveFileName(self, "Save CSV", "", "CSV Files (*.csv)")
        if file_path:
            try:
                with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow(["ID", "Name", "Email", "Phone", "Company", "Address", "Notes", "Tags", "Created At", "Updated At"])
                    for customer in self.customers:
                        writer.writerow([customer.id, customer.name, customer.email, customer.phone or "", customer.company or "", customer.address or "", customer.notes or "", customer.tags or "", customer.created_at, customer.updated_at])
                QMessageBox.information(self, "Export", "Customers exported successfully.")
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Failed to export: {str(e)}")
