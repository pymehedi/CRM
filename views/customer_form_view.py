from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QTextEdit, QPushButton, QMessageBox, QComboBox, QFileDialog, QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget, QWidget
from PyQt6.QtCore import pyqtSignal, Qt
import os
import subprocess
from models.attachment import Attachment

class CustomerFormView(QDialog):
    customer_saved = pyqtSignal(dict)  # Emits customer data dict

    def __init__(self, customer=None):
        super().__init__()
        self.customer = customer
        self.setWindowTitle("Add Customer" if not customer else "Edit Customer")
        self.setGeometry(300, 300, 400, 600)
        self.attachments = []
        self.init_ui()

    def init_ui(self):
        self.tabs = QTabWidget()
        layout = QVBoxLayout()
        layout.addWidget(self.tabs)

        # Customer Info Tab
        info_tab = QWidget()
        info_layout = QVBoxLayout()

        self.name_label = QLabel("Name:")
        self.name_input = QLineEdit()
        self.name_input.setText(self.customer.name if self.customer else "")

        self.email_label = QLabel("Email:")
        self.email_input = QLineEdit()
        self.email_input.setText(self.customer.email if self.customer else "")

        self.phone_label = QLabel("Phone:")
        self.phone_input = QLineEdit()
        self.phone_input.setText(self.customer.phone if self.customer else "")

        self.company_label = QLabel("Company:")
        self.company_input = QLineEdit()
        self.company_input.setText(self.customer.company if self.customer else "")

        self.address_label = QLabel("Address:")
        self.address_input = QTextEdit()
        self.address_input.setPlainText(self.customer.address if self.customer else "")

        self.notes_label = QLabel("Notes:")
        self.notes_input = QTextEdit()
        self.notes_input.setPlainText(self.customer.notes if self.customer else "")

        self.tags_label = QLabel("Tags:")
        self.tags_input = QComboBox()
        self.tags_input.setEditable(True)
        self.tags_input.addItems(["", "Hot", "VIP", "Inactive"])
        if self.customer and self.customer.tags:
            self.tags_input.setCurrentText(self.customer.tags)

        info_layout.addWidget(self.name_label)
        info_layout.addWidget(self.name_input)
        info_layout.addWidget(self.email_label)
        info_layout.addWidget(self.email_input)
        info_layout.addWidget(self.phone_label)
        info_layout.addWidget(self.phone_input)
        info_layout.addWidget(self.company_label)
        info_layout.addWidget(self.company_input)
        info_layout.addWidget(self.address_label)
        info_layout.addWidget(self.address_input)
        info_layout.addWidget(self.notes_label)
        info_layout.addWidget(self.notes_input)
        info_layout.addWidget(self.tags_label)
        info_layout.addWidget(self.tags_input)

        info_tab.setLayout(info_layout)
        self.tabs.addTab(info_tab, "Customer Info")

        # Attachments Tab
        attachments_tab = QWidget()
        attachments_layout = QVBoxLayout()

        self.attachments_label = QLabel("Attachments:")
        self.attachments_table = QTableWidget()
        self.attachments_table.setColumnCount(4)
        self.attachments_table.setHorizontalHeaderLabels(["File Name", "Upload Date", "View", "Delete"])
        header = self.attachments_table.horizontalHeader()
        if header:
            header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.attachments_table.setMaximumHeight(200)
        self.add_attachment_button = QPushButton("Add Attachment")
        self.add_attachment_button.clicked.connect(self.add_attachment)

        attachment_layout = QHBoxLayout()
        attachment_layout.addWidget(self.add_attachment_button)
        attachment_layout.addStretch()

        attachments_layout.addWidget(self.attachments_label)
        attachments_layout.addWidget(self.attachments_table)
        attachments_layout.addLayout(attachment_layout)

        attachments_tab.setLayout(attachments_layout)
        self.tabs.addTab(attachments_tab, "Attachments")

        if self.customer:
            self.load_attachments()

        button_layout = QHBoxLayout()
        self.save_button = QPushButton("Save")
        self.save_button.clicked.connect(self.save_customer)
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject)

        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)

        self.setLayout(layout)

    def save_customer(self):
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip() or None
        company = self.company_input.text().strip() or None
        address = self.address_input.toPlainText().strip() or None
        notes = self.notes_input.toPlainText().strip() or None

        if not name or not email:
            QMessageBox.warning(self, "Input Error", "Name and Email are required.")
            return

        tags = self.tags_input.currentText().strip() or None

        customer_data = {
            'id': self.customer.id if self.customer else None,
            'name': name,
            'email': email,
            'phone': phone,
            'company': company,
            'address': address,
            'notes': notes,
            'tags': tags
        }
        self.customer_saved.emit(customer_data)
        self.accept()

    def add_attachment(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select File", "", "All Files (*)")
        if file_path:
            filename = os.path.basename(file_path)
            row = self.attachments_table.rowCount()
            self.attachments_table.insertRow(row)
            self.attachments_table.setItem(row, 0, QTableWidgetItem(filename))
            self.attachments_table.setItem(row, 1, QTableWidgetItem("New"))  # Placeholder for upload date
            view_button = QPushButton("View")
            view_button.clicked.connect(lambda: self.view_attachment(file_path))
            self.attachments_table.setCellWidget(row, 2, view_button)
            delete_button = QPushButton("Delete")
            delete_button.clicked.connect(lambda: self.delete_attachment(row))
            self.attachments_table.setCellWidget(row, 3, delete_button)
            self.attachments.append(file_path)

    def view_attachment(self, file_path):
        try:
            if os.name == 'nt':  # Windows
                os.startfile(file_path)
            else:  # Linux/Mac
                subprocess.run(['xdg-open', file_path])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Could not open file: {str(e)}")

    def delete_attachment(self, row):
        # For new attachments, just remove from list
        if row < len(self.attachments):
            del self.attachments[row]
        self.attachments_table.removeRow(row)

    def load_attachments(self):
        if self.customer:
            attachments = Attachment.get_attachments_for_customer(self.customer.id)
            for att in attachments:
                row = self.attachments_table.rowCount()
                self.attachments_table.insertRow(row)
                self.attachments_table.setItem(row, 0, QTableWidgetItem(att.filename))
                self.attachments_table.setItem(row, 1, QTableWidgetItem(str(att.uploaded_at)))
                view_button = QPushButton("View")
                view_button.clicked.connect(lambda: self.view_attachment(att.filepath))
                self.attachments_table.setCellWidget(row, 2, view_button)
                delete_button = QPushButton("Delete")
                delete_button.clicked.connect(lambda: self.delete_existing_attachment(att.id, row))
                self.attachments_table.setCellWidget(row, 3, delete_button)
                self.attachments.append(att.filepath)

    def delete_existing_attachment(self, attachment_id, row):
        reply = QMessageBox.question(self, "Confirm Delete", "Are you sure you want to delete this attachment?", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            Attachment.delete_attachment(attachment_id)
            self.attachments_table.removeRow(row)
            if row < len(self.attachments):
                del self.attachments[row]
