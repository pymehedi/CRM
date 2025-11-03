from models.customer import Customer
from models.activity_log import ActivityLog
from models.attachment import Attachment
from views.customer_list_view import CustomerListView
from views.customer_form_view import CustomerFormView
from views.activity_log_view import ActivityLogView
from PyQt6.QtWidgets import QMessageBox
import os

class CustomerController:
    def __init__(self, main_window):
        self.main_window = main_window
        self.customer_list_view = None
        self.customer_form_view = None
        self.customers = []
        self.current_sort = 'name'

    def show_customer_management(self):
        if not self.customer_list_view:
            self.customer_list_view = CustomerListView()
            self.customer_list_view.add_customer_requested.connect(self.add_customer)
            self.customer_list_view.edit_customer_requested.connect(self.edit_customer)
            self.customer_list_view.delete_customer_requested.connect(self.delete_customer)
            self.customer_list_view.view_details_requested.connect(self.view_customer_details)
            self.customer_list_view.view_activity_log_requested.connect(self.view_activity_log)
            self.customer_list_view.sort_requested.connect(self.sort_customers)
            self.customer_list_view.search_requested.connect(self.search_customers)
        self.load_customers()
        self.customer_list_view.show()

    def load_customers(self, sort_by=None):
        if sort_by is None:
            sort_by = self.current_sort
        self.customers = Customer.get_all(sort_by=sort_by)
        if self.customer_list_view:
            self.customer_list_view.set_customers(self.customers)

    def add_customer(self):
        self.customer_form_view = CustomerFormView()
        self.customer_form_view.customer_saved.connect(self.save_customer)
        self.customer_form_view.exec()

    def edit_customer(self, customer_id):
        customer = Customer.get_by_id(customer_id)
        if customer:
            self.customer_form_view = CustomerFormView(customer)
            self.customer_form_view.customer_saved.connect(self.save_customer)
            self.customer_form_view.exec()
        else:
            QMessageBox.warning(self.customer_list_view, "Error", "Customer not found.")

    def save_customer(self, customer_data):
        user_id = getattr(self.main_window, 'current_user_id', None)  # Assuming main_window has current_user_id
        if customer_data['id']:
            # Update
            success = Customer.update(customer_data['id'], customer_data['name'], customer_data['email'], customer_data['phone'], customer_data['company'], customer_data['address'], customer_data['notes'], customer_data.get('tags'))
            if success:
                ActivityLog.log_action(customer_data['id'], user_id, 'updated', f"Updated customer: {customer_data['name']}")
                # Handle attachments for existing customer
                self.save_attachments(customer_data['id'])
                QMessageBox.information(self.customer_form_view, "Success", "Customer updated successfully.")
                self.load_customers()
            else:
                QMessageBox.warning(self.customer_form_view, "Error", "Failed to update customer. Email may already exist.")
        else:
            # Create
            success = Customer.create(customer_data['name'], customer_data['email'], customer_data['phone'], customer_data['company'], customer_data['address'], customer_data['notes'], customer_data.get('tags'))
            if success:
                # Get the new customer ID
                new_customer = Customer.search(customer_data['email'])[0]
                ActivityLog.log_action(new_customer.id, user_id, 'created', f"Created customer: {customer_data['name']}")
                # Handle attachments for new customer
                self.save_attachments(new_customer.id)
                QMessageBox.information(self.customer_form_view, "Success", "Customer added successfully.")
                self.load_customers()
            else:
                QMessageBox.warning(self.customer_form_view, "Error", "Failed to add customer. Email may already exist.")

    def delete_customer(self, customer_id):
        user_id = getattr(self.main_window, 'current_user_id', None)
        customer = Customer.get_by_id(customer_id)
        if customer:
            ActivityLog.log_action(customer_id, user_id, 'deleted', f"Deleted customer: {customer.name}")
        success = Customer.delete(customer_id)
        if success:
            QMessageBox.information(self.customer_list_view, "Success", "Customer deleted successfully.")
            self.load_customers()
        else:
            QMessageBox.warning(self.customer_list_view, "Error", "Failed to delete customer.")

    def view_customer_details(self, customer_id):
        customer = Customer.get_by_id(customer_id)
        if customer:
            details = f"ID: {customer.id}\nName: {customer.name}\nEmail: {customer.email}\nPhone: {customer.phone or 'N/A'}\nCompany: {customer.company or 'N/A'}\nAddress: {customer.address or 'N/A'}\nNotes: {customer.notes or 'N/A'}\nTags: {customer.tags or 'N/A'}\nCreated: {customer.created_at}\nUpdated: {customer.updated_at}"
            QMessageBox.information(self.customer_list_view, "Customer Details", details)
        else:
            QMessageBox.warning(self.customer_list_view, "Error", "Customer not found.")

    def view_activity_log(self, customer_id):
        customer = Customer.get_by_id(customer_id)
        if customer:
            log_view = ActivityLogView(customer_id, customer.name)
            log_view.exec()
        else:
            QMessageBox.warning(self.customer_list_view, "Error", "Customer not found.")

    def save_attachments(self, customer_id):
        if self.customer_form_view:
            attachments = self.customer_form_view.attachments
            # Note: Existing attachments are handled in the view, so we only add new ones
            # Add new attachments
            for file_path in attachments:
                filename = os.path.basename(file_path)
                # Copy file to a safe location (e.g., attachments folder)
                attachments_dir = 'attachments'
                os.makedirs(attachments_dir, exist_ok=True)
                import shutil
                dest_path = os.path.abspath(os.path.join(attachments_dir, f"{customer_id}_{filename}"))
                shutil.copy(file_path, dest_path)
                Attachment.create(customer_id, filename, dest_path)

    def sort_customers(self, sort_by):
        self.current_sort = sort_by
        self.load_customers(sort_by=sort_by)

    def search_customers(self, query, sort_by):
        if query:
            self.customers = Customer.search(query, sort_by=sort_by)
        else:
            self.customers = Customer.get_all(sort_by=sort_by)
        if self.customer_list_view:
            self.customer_list_view.set_customers(self.customers)
