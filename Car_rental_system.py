import json
import hashlib
import random
import string
from abc import ABC, abstractmethod
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QTableWidget, QTableWidgetItem,
    QComboBox, QDateEdit, QDialog,QTabWidget,
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QIntValidator

                        #___________________| CAR RENTAL SYSTEM |___________________________#

class Car:
    def __init__(self):
        """Initialize car information fields and JSON filename for storage"""
        self.car_info = ['Car name', 'Number plate', 'Seating capacity', 'Price per day', 'Status']
        self.filename = 'garage.json'

    def add_car(self, car_id, car_name, number_plate, seating_capacity, price):
        """Add a new car to the garage database"""
        try:
            with open(self.filename, 'r') as f:
                inv = json.load(f)
        except (FileNotFoundError, json.decoder.JSONDecodeError):
            inv = {}

        inv[car_id] = [car_name, number_plate, seating_capacity, price, 'Not reserved']
        with open(self.filename, 'w') as f:
            json.dump(inv,f, indent=4)
        return True

    def remove_car(self, car_id):
        """Remove a car from the garage database"""
        try:
            with open(self.filename, 'r') as f:
                inv = json.load(f)
            if car_id in inv:
                del inv[car_id]
                with open(self.filename, 'w') as f:
                    json.dump(inv, f, indent=4)
                return True
            return False
        except Exception as e:
            print('Error:', e)
            return False

    def show_garage(self):
        """Display all cars in the garage"""
        try:
            with open(self.filename, 'r') as f:
                return json.load(f)
        except:
            return {}

    def update_car_status(self, car_id, status):
        """Update the reservation status of a car"""
        garage = self.show_garage()
        if car_id in garage:
            garage[car_id][-1] = status
            with open(self.filename, 'w') as f:
                json.dump(garage, f, indent=4)
            return True
        return False


# Abstract base class for person
class Person(ABC):
    def __init__(self):
        """Initialize common person attributes"""
        self.ur_name = None
        self.pss = None
        self.id = None
        self.first_name = None
        self.second_name = None
        self.address = None

    @abstractmethod
    def login(self,username,password): pass

    @abstractmethod
    def create_acc(self): pass


# Administrator class inheriting from Person
class Administrator(Person):
    admin_file = "admin.json"

    def __init__(self):
        """Initialize administrator with car management capabilities"""
        super().__init__()
        self.car = Car()

    def create_acc(self, username=None, password=None, first_name=None, last_name=None):
        """Create a new administrator account"""
        self.ur_name = username
        self.pss = hashlib.sha256(password.encode()).hexdigest()
        self.first_name = first_name
        self.second_name = last_name

        try:
            with open(self.admin_file, 'r') as f:
                data = json.load(f)
        except:
            data = {}

        self.id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        data[self.id] = {
            "username": self.ur_name,
            "password": self.pss,
            "First Name": self.first_name,
            "Last Name": self.second_name
        }
        with open(self.admin_file, 'w') as f:
            json.dump(data, f, indent=4)
        return self.id

    def login(self, username, password):
        """Authenticate administrator login"""
        psw = hashlib.sha256(password.encode()).hexdigest()
        try:
            with open(self.admin_file, 'r') as f:
                acc_data = json.load(f)
        except:
            return False, None

        for admin_id, info in acc_data.items():
            if info["username"] == username and info["password"] == psw:
                return True, admin_id
        return False, None

    def generate_reserved_cars_report(self):
        """Generate report of all reserved cars"""
        garage = self.car.show_garage()
        reserved_cars = []
        for cid, details in garage.items():
            if details[-1] == "Reserved":
                reserved_cars.append((cid, details))
        return reserved_cars
    @staticmethod
    def generate_customer_report():
        """Generate report of all customer accounts"""
        try:
            with open("user.json", "r") as f:
                users = json.load(f)
            return users
        except:
            return {}


# User class for customer
class User(Person):
    user_file = "user.json"

    def __init__(self):
        """Initialize user attributes"""
        super().__init__()

    def create_acc(self, username, password, first_name, last_name, address):
        """Create a new user account"""
        self.ur_name = username
        self.pss = hashlib.sha256(password.encode()).hexdigest()
        self.first_name = first_name
        self.second_name = last_name
        self.address = address

        try:
            with open(self.user_file, 'r') as f:
                data = json.load(f)
        except:
            data = {}

        self.id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        data[self.id] = {
            "username": self.ur_name,
            "password": self.pss,
            "First Name": self.first_name,
            "Last Name": self.second_name,
            "Address": self.address
        }
        with open(self.user_file, 'w') as f:
            json.dump(data, f, indent=4)
        return self.id

    def login(self, username, password):
        """Authenticate user login"""
        psw = hashlib.sha256(password.encode()).hexdigest()
        try:
            with open(self.user_file, 'r') as f:
                data = json.load(f)
        except:
            return False, None, None

        for uid, info in data.items():
            if info['username'] == username and info['password'] == psw:
                return True, uid, info['username']

        return False, None, None

#mockpayment class for payment procedure
class MockPaymentAPI:
    def __init__(self):
        """Initialize mock payment system with test card data"""
        self.file = "cards.json"
        self.load_cards()

    def load_cards(self):
        """Load card data from file or initialize default test cards"""
        try:
            with open(self.file, mode='r') as f:
                self.card_balance = json.load(f)
        except FileNotFoundError:
            self.card_balance = {"4242424242424242": 50000, "1111222233334444": 5000000000}
            self.save_cards()

    def save_cards(self):
        """Save current card balances to file"""
        with open(self.file, mode='w') as f:
            json.dump(self.card_balance, f, indent=4)

    def process_payment(self, card_no, amount):
        """Process a payment transaction with mock API"""
        if card_no not in self.card_balance:
            return {"success": False, "message": "Card not recognized"}

        if self.card_balance[card_no] < amount:
            return {"success": False, "message": "Insufficient Funds"}

        self.card_balance[card_no] -= amount
        self.save_cards()
        return {"success": True, "message": "Payment Successful"}


# Class to manage car rentals
class Rental:
    rental_file = "rentals.json"
    def __init__(self, rental_id=None, user_id=None, car_id=None, start_date=None, end_date=None):
        """Initialize rental information"""
        self.rental_id = rental_id or ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        self.user_id = user_id
        self.car_id = car_id
        self.start_date = start_date
        self.end_date = end_date
        self.rental_amount = 0.0
        self.rental_status = "active"
        self.car = Car()

    def calculate_rent(self):
        """Calculate rental cost based on duration and car price"""
        garage = self.car.show_garage()
        try:
            start = datetime.strptime(self.start_date, "%Y-%m-%d").date()
            end = datetime.strptime(self.end_date, "%Y-%m-%d").date()
            days = (end - start).days + 1
            if days <= 0:
                return False, 0.0, "End date must be after start date."

            price_per_day = float(garage[self.car_id][3])
            rent = days * price_per_day

            # discounts = {'a': (2, 0.05), 'b': (7, 0.10), 'c': (30, 0.20)}
            # package = None  # No package selection in GUI version

            self.rental_amount = rent
            return True, rent, f"Rental amount for {days} days is: Rs. {rent:.2f}"
        except ValueError as ve:
            return False, 0.0, f"Invalid date or rental period: {ve}"

    def save_rental(self):
        """Save rental information to file"""
        try:
            with open(Rental.rental_file, 'r') as f:
                data = json.load(f)
        except (FileNotFoundError, json.decoder.JSONDecodeError):
            data = []

        data.append({
            "rental_id": self.rental_id,
            "user_id": self.user_id,
            "car_id": self.car_id,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "rental_amount": self.rental_amount,
            "rental status": self.rental_status
        })
        with open(self.rental_file, 'w') as f:
            json.dump(data, f, indent=4)

    @staticmethod
    def show_user_rentals(user_id):
        """Display all rentals for a specific user"""
        try:
            with open(Rental.rental_file, 'r') as f:
                rentals = json.load(f)
        except:
            rentals = []

        user_rentals = [r for r in rentals if r['user_id'] == user_id]
        return user_rentals

    def user_active_rental(self, user):
        """Check if user has any active rentals"""
        try:
            with open(Rental.rental_file, "r") as f:
                rentals = json.load(f)
            for r in rentals:
                if r["user_id"] == user and r.get("rental status", "active") == "active":
                    return True
        except:
            pass
        return False

    def load_rentals(self):
        """Load all rental records from file"""
        try:
            with open(Rental.rental_file, "r") as f:
                data = json.load(f)
                return data
        except FileNotFoundError:
            return []

    def return_car(self, actual_return_date):
        """Process car return and calculate any late fees"""
        history = self.load_rentals()
        garage = self.car.show_garage()
        returned = False

        for rental in history:
            if rental["user_id"] == self.user_id and rental["car_id"] == self.car_id and rental.get("rental status",
                                                                                                    "active") == "active":
                rental["actual_return_date"] = actual_return_date
                planned_return = datetime.strptime(rental["end_date"], "%Y-%m-%d")
                actual_return = datetime.strptime(actual_return_date, "%Y-%m-%d")

                late_days = (actual_return - planned_return).days
                fine = 0
                if late_days > 0:
                    price_per_day = float(garage[self.car_id][3])
                    fine = price_per_day * late_days
                    rental["fine"] = fine

                rental["rental status"] = "Returned"
                returned = True
                break

        if returned:
            with open(self.rental_file, "w") as f:
                json.dump(history, f, indent=4)

            if self.car_id in garage:
                garage[self.car_id][-1] = "Not reserved"
                with open(self.car.filename, "w") as f:
                    json.dump(garage, f, indent=4)
            return True, fine if fine > 0 else 0
        else:
            return False, 0


# GUI Classes
class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.user_window=None
        self.setWindowTitle("Car Rental System - Login")
        self.setGeometry(100, 100, 800, 650)
        self.setStyleSheet("""
            QMainWindow {
                background-image: url('main window bg.png');
                background-repeat: no-repeat;
                background-position: center;
                background-attachment: fixed;
                background-size: cover;
            }
        """)
        # self.setStyleSheet("background-color: white;")

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.layout = QVBoxLayout()
        self.central_widget.setLayout(self.layout)

        self.init_ui()

    def init_ui(self):
        self.welcome_label = QLabel("------Welcome to Car Rental System------")
        self.welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.welcome_label.setStyleSheet("font-size: 24px; font-weight: bold;")
        self.layout.addWidget(self.welcome_label)

        self.login_type = QComboBox()
        self.login_type.addItems(["Admin Login", "User Login", "Create Admin Account", "Create User Account"])
        self.login_type.setStyleSheet("""
            QComboBox {
                background-color: #f0f0f0;     /* Light gray background */
                color: #333333;                /* Dark text */
                border: 1px solid #888888;
                border-radius: 5px;
                padding: 5px;
            }
            QComboBox::drop-down {
                background-color: #cccccc;     /* Dropdown arrow area */
            }
            QComboBox QAbstractItemView {
                background-color: white;       /* Dropdown list background */
                selection-background-color: #4CAF50;  /* Highlight when selecting item */
                selection-color: white;
            }
        """)
        self.layout.addWidget(self.login_type)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.layout.addWidget(self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.layout.addWidget(self.password_input)

        # Additional fields for account creation
        self.first_name_input = QLineEdit()
        self.first_name_input.setPlaceholderText("First Name")
        self.first_name_input.hide()
        self.layout.addWidget(self.first_name_input)

        self.last_name_input = QLineEdit()
        self.last_name_input.setPlaceholderText("Last Name")
        self.last_name_input.hide()
        self.layout.addWidget(self.last_name_input)

        self.address_input = QLineEdit()
        self.address_input.setPlaceholderText("Address (User only)")
        self.address_input.hide()
        self.layout.addWidget(self.address_input)

        self.submit_button = QPushButton("Submit")
        self.submit_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;   /* Green */
                color: white;                /* Text color */
                border-radius: 10px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;   /* Darker green on hover */
            }
        """)
        self.submit_button.clicked.connect(self.handle_submit)
        self.layout.addWidget(self.submit_button)

        self.garage_button = QPushButton("View Garage")
        self.garage_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;   /* Blue */
                color: white;
                border-radius: 10px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;   /* Darker blue on hover */
            }
        """)
        self.garage_button.clicked.connect(self.view_garage)
        self.layout.addWidget(self.garage_button)

        self.login_type.currentTextChanged.connect(self.update_ui)

    def update_ui(self, text):
        if "Create" in text:
            self.first_name_input.show()
            self.last_name_input.show()
            if "User" in text:
                self.address_input.show()
            else:
                self.address_input.hide()
        else:
            self.first_name_input.hide()
            self.last_name_input.hide()
            self.address_input.hide()

    def handle_submit(self):
        login_type = self.login_type.currentText()
        username = self.username_input.text()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(self, "Error", "Username and password are required!")
            return

        if login_type == "Admin Login":
            admin = Administrator()
            success, admin_id = admin.login(username, password)
            if success:
                self.admin_window = AdminWindow(admin_id)
                self.admin_window.show()
                self.hide()
            else:
                QMessageBox.warning(self, "Error", "Invalid admin credentials!")

        elif login_type == "User Login":
            self.handle_user_login(username,password)


        elif login_type == "Create Admin Account":
            first_name = self.first_name_input.text()
            last_name = self.last_name_input.text()

            if not first_name or not last_name:
                QMessageBox.warning(self, "Error", "All fields are required!")
                return

            if len(password) < 8:
                QMessageBox.warning(self, "Error", "Password must be at least 8 characters!")
                return

            admin = Administrator()
            admin_id = admin.create_acc(username, password, first_name, last_name)
            QMessageBox.information(self, "Success", f"Admin account created with ID: {admin_id}")

        elif login_type == "Create User Account":
            first_name = self.first_name_input.text()
            last_name = self.last_name_input.text()
            address = self.address_input.text()

            if not first_name or not last_name or not address:
                QMessageBox.warning(self, "Error", "All fields are required!")
                return

            if len(password) < 8:
                QMessageBox.warning(self, "Error", "Password must be at least 8 characters!")
                return

            user = User()
            user_id = user.create_acc(username, password, first_name, last_name, address)
            QMessageBox.information(self, "Success", f"User account created with ID: {user_id}")
    def handle_user_login(self,username,password):
            user = User()
            success, user_id, uname = user.login(username, password)
            try:

                if success:

                        if hasattr(self, 'user_window') and self.user_window:
                            self.user_window.close()

                        # Create new user window
                        self.user_window = UserWindow(user_id, uname)
                        self.user_window.show()

                        # Debug print to verify window creation
                        print("UserWindow created and shown")

                        # Close login window
                        self.close()

                else:
                    QMessageBox.warning(self, "Login Failed",
                                    "Invalid username or password.\n"
                                    "Please try again or create an account.")

            except Exception as e:
                   print(f"Error showing user window: {str(e)}")  # Print actual error
                   QMessageBox.critical(self, "Error",
                                         f"Failed to open user window:\n{str(e)}")



    def view_garage(self):
        car = Car()
        garage = car.show_garage()

        if not garage:
            QMessageBox.information(self, "Garage", "The garage is empty.")
            return

        self.garage_window = QDialog(self)
        self.garage_window.setWindowTitle("Available Cars")
        self.garage_window.setGeometry(200, 200, 800, 400)

        layout = QVBoxLayout()
        self.garage_window.setLayout(layout)

        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(["Car ID", "Name", "Number Plate", "Seats", "Price/Day", "Status"])

        table.setRowCount(len(garage))
        for i, (car_id, details) in enumerate(garage.items()):
            table.setItem(i, 0, QTableWidgetItem(car_id))
            for j in range(5):
                table.setItem(i, j + 1, QTableWidgetItem(str(details[j])))

        layout.addWidget(table)
        self.garage_window.exec()


class AdminWindow(QMainWindow):
    def __init__(self, admin_id):
        super().__init__()
        self.admin_id = admin_id
        self.setWindowTitle(f"Car Rental System - Admin Panel")
        self.setGeometry(100, 100, 800, 650)
        self.setStyleSheet("""
            QMainWindow {
                background-image: url('admin_bg.png');
                background-repeat: no-repeat;
                background-position: Top;
                background-attachment: fixed;
                background-size: cover;
            }
        """)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.layout = QVBoxLayout()
        self.central_widget.setLayout(self.layout)

        self.init_ui()

    def init_ui(self):
        self.welcome_label = QLabel(f"Welcome Admin {self.admin_id}")
        self.welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.welcome_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        self.layout.addWidget(self.welcome_label)

        self.tab_widget = QTabWidget()
        self.layout.addWidget(self.tab_widget)

        # Add Car Tab
        self.add_car_tab = QWidget()
        self.add_car_layout = QVBoxLayout()
        self.add_car_tab.setLayout(self.add_car_layout)

        self.car_id_input = QLineEdit()
        self.car_id_input.setPlaceholderText("6-digit Car ID")
        self.add_car_layout.addWidget(QLabel("Car ID:"))
        self.add_car_layout.addWidget(self.car_id_input)

        self.car_name_input = QLineEdit()
        self.car_name_input.setPlaceholderText("Car Name/Brand")
        self.add_car_layout.addWidget(QLabel("Car Name:"))
        self.add_car_layout.addWidget(self.car_name_input)

        self.number_plate_input = QLineEdit()
        self.number_plate_input.setPlaceholderText("ABC123")
        self.add_car_layout.addWidget(QLabel("Number Plate:"))
        self.add_car_layout.addWidget(self.number_plate_input)

        self.seating_capacity_input = QLineEdit()
        self.seating_capacity_input.setValidator(QIntValidator(2, 15))
        self.seating_capacity_input.setPlaceholderText("2-15")
        self.add_car_layout.addWidget(QLabel("Seating Capacity:"))
        self.add_car_layout.addWidget(self.seating_capacity_input)

        self.price_input = QLineEdit()
        self.price_input.setValidator(QIntValidator(300, 1500))
        self.price_input.setPlaceholderText("300-1500")
        self.add_car_layout.addWidget(QLabel("Price per Day:"))
        self.add_car_layout.addWidget(self.price_input)

        self.add_car_button = QPushButton("Add Car")
        self.add_car_button.setStyleSheet("""
        QPushButton {
            background-color: #4CAF50;     /* Green background */
            color: white;                  /* White text */
            border: none;
            border-radius: 8px;
            padding: 10px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #45a049;     /* Darker green on hover */
        }
        """)
        self.add_car_button.clicked.connect(self.add_car)
        self.add_car_layout.addWidget(self.add_car_button)

        # Remove Car Tab
        self.remove_car_tab = QWidget()
        self.remove_car_layout = QVBoxLayout()
        self.remove_car_tab.setLayout(self.remove_car_layout)

        self.remove_car_id_input = QLineEdit()
        self.remove_car_id_input.setPlaceholderText("Enter Car ID to remove")
        self.remove_car_layout.addWidget(QLabel("Car ID to Remove:"))
        self.remove_car_layout.addWidget(self.remove_car_id_input)

        self.remove_car_button = QPushButton("Remove Car")
        self.remove_car_button.setStyleSheet("""
        QPushButton {
            background-color: #2196F3;
            color: white;
            border: 2px solid #1976D2;
            border-radius: 6px;
            padding: 8px 12px;
        }
        QPushButton:hover {
            background-color: #1976D2;
        }
        """)

        self.remove_car_button.clicked.connect(self.remove_car)
        self.remove_car_layout.addWidget(self.remove_car_button)

        # Reports Tab
        self.reports_tab = QWidget()
        self.reports_layout = QVBoxLayout()
        self.reports_tab.setLayout(self.reports_layout)

        self.reserved_cars_button = QPushButton("View Reserved Cars")
        self.reserved_cars_button.clicked.connect(self.show_reserved_cars)
        self.reports_layout.addWidget(self.reserved_cars_button)

        self.customers_button = QPushButton("View Customers")
        self.customers_button.clicked.connect(self.show_customers)
        self.reports_layout.addWidget(self.customers_button)

        self.tab_widget.addTab(self.add_car_tab, "Add Car")
        self.tab_widget.addTab(self.remove_car_tab, "Remove Car")
        self.tab_widget.addTab(self.reports_tab, "Reports")

        self.logout_button = QPushButton("Logout")
        self.logout_button.setStyleSheet("""
        QPushButton {
            background-color: #f44336;
            color: white;
            border-radius: 6px;
            padding: 10px 15px;
        }
        QPushButton:hover {
            background-color: #d32f2f;
        }
        """)

        self.logout_button.clicked.connect(self.logout)
        self.layout.addWidget(self.logout_button)

    def add_car(self):
        car_id = self.car_id_input.text()
        car_name = self.car_name_input.text()
        number_plate = self.number_plate_input.text()
        seating_capacity = self.seating_capacity_input.text()
        price = self.price_input.text()

        if not all([car_id, car_name, number_plate, seating_capacity, price]):
            QMessageBox.warning(self, "Error", "All fields are required!")
            return

        if len(car_id) != 6 or not car_id.isdigit():
            QMessageBox.warning(self, "Error", "Car ID must be exactly 6 digits!")
            return

        if len(number_plate) != 6 or not (number_plate[:3].isalpha() and number_plate[3:].isdigit()):
            QMessageBox.warning(self, "Error", "Number Plate must be 3 letters followed by 3 digits!")
            return

        car = Car()
        try:
            if car.add_car(car_id, car_name, number_plate, int(seating_capacity), int(price)):
                QMessageBox.information(self, "Success", f"Car {car_id} successfully added!")
                self.car_id_input.clear()
                self.car_name_input.clear()
                self.number_plate_input.clear()
                self.seating_capacity_input.clear()
                self.price_input.clear()
            else:
                QMessageBox.warning(self, "Error", "Car ID or Number Plate already exists!")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"An error occurred: {str(e)}")

    def remove_car(self):
        car_id = self.remove_car_id_input.text()
        if not car_id:
            QMessageBox.warning(self, "Error", "Please enter a Car ID!")
            return

        car = Car()
        if car.remove_car(car_id):
            QMessageBox.information(self, "Success", f"Car {car_id} removed!")
            self.remove_car_id_input.clear()
        else:
            QMessageBox.warning(self, "Error", "Car ID not found!")

    def show_reserved_cars(self):
        admin = Administrator()
        reserved_cars = admin.generate_reserved_cars_report()

        if not reserved_cars:
            QMessageBox.information(self, "Reserved Cars", "No cars are currently reserved.")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Reserved Cars Report")
        dialog.setGeometry(200, 200, 800, 400)

        layout = QVBoxLayout()
        dialog.setLayout(layout)

        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(["Car ID", "Name", "Number Plate", "Seats", "Price/Day", "Status"])

        table.setRowCount(len(reserved_cars))
        for i, (car_id, details) in enumerate(reserved_cars):
            table.setItem(i, 0, QTableWidgetItem(car_id))
            for j in range(5):
                table.setItem(i, j + 1, QTableWidgetItem(str(details[j])))

        layout.addWidget(table)
        dialog.exec()

    def show_customers(self):
        admin = Administrator()
        customers = admin.generate_customer_report()

        if not customers:
            QMessageBox.information(self, "Customers", "No customer data available.")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Customer Report")
        dialog.setGeometry(200, 200, 800, 400)

        layout = QVBoxLayout()
        dialog.setLayout(layout)

        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["User ID", "Username", "First Name", "Last Name", "Address"])

        table.setRowCount(len(customers))
        for i, (user_id, details) in enumerate(customers.items()):
            table.setItem(i, 0, QTableWidgetItem(user_id))
            table.setItem(i, 1, QTableWidgetItem(details["username"]))
            table.setItem(i, 2, QTableWidgetItem(details["First Name"]))
            table.setItem(i, 3, QTableWidgetItem(details["Last Name"]))
            table.setItem(i, 4, QTableWidgetItem(details.get("Address", "")))

        layout.addWidget(table)
        dialog.exec()

    def logout(self):
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()
class PaymentDialog(QDialog):
    def __init__(self, amount_due, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Payment")
        self.setGeometry(300, 300, 300, 150)

        layout = QVBoxLayout()
        layout.addWidget(QLabel(f"Amount to pay: Rs.{amount_due:.2f}"))

        self.card_input = QLineEdit()
        self.card_input.setPlaceholderText("Enter Card Number")
        layout.addWidget(self.card_input)

        self.pay_button = QPushButton("Pay")
        self.pay_button.clicked.connect(self.process_payment)
        layout.addWidget(self.pay_button)

        self.setLayout(layout)
        self.amount = amount_due
        self.accepted = False

    def process_payment(self):
        card = self.card_input.text().strip()
        api = MockPaymentAPI()
        result = api.process_payment(card, self.amount)
        if result["success"]:
            QMessageBox.information(self, "Success", result["message"])
            self.accepted = True
            self.accept()
        else:
            QMessageBox.warning(self, "Failed", result["message"])


class UserWindow(QMainWindow):
    def __init__(self, user_id, username):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.setWindowTitle(f"Car Rental System - Welcome {username}")
        self.setGeometry(100, 100, 800, 650)
        self.setStyleSheet("""
            QMainWindow {
                background-image: url('user_bg.png');
                background-repeat: no-repeat;
                background-position: center;
                background-attachment: fixed;
                background-size: cover;
            }
        """)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.layout = QVBoxLayout()
        self.central_widget.setLayout(self.layout)

        self.init_ui()

    def init_ui(self):
        self.welcome_label = QLabel(f"Welcome {self.username} (ID: {self.user_id})")
        self.welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.welcome_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        self.layout.addWidget(self.welcome_label)

        self.tab_widget = QTabWidget()
        self.layout.addWidget(self.tab_widget)

        # View Garage Tab
        self.garage_tab = QWidget()
        self.garage_layout = QVBoxLayout()
        self.garage_tab.setLayout(self.garage_layout)

        self.view_garage_button = QPushButton("View Available Cars")
        self.view_garage_button.clicked.connect(self.view_garage)
        self.garage_layout.addWidget(self.view_garage_button)

        # Rent Car Tab
        self.rent_tab = QWidget()
        self.rent_layout = QVBoxLayout()
        self.rent_tab.setLayout(self.rent_layout)

        self.car_id_rent_input = QLineEdit()
        self.car_id_rent_input.setPlaceholderText("Enter Car ID to rent")
        self.rent_layout.addWidget(QLabel("Car ID:"))
        self.rent_layout.addWidget(self.car_id_rent_input)
        # self.start_date.setMinimumDate(QDate.currentDate())

        # 1. Create the date widgets (with calendar popup enabled IN CONSTRUCTOR)
        self.start_date_edit = QDateEdit(calendarPopup=True)  # ← Must be here
        self.start_date_edit.setDisplayFormat("MM/dd/yyyy")
        self.start_date_edit.setDate(QDate.currentDate())

        self.end_date_edit = QDateEdit(calendarPopup=True)  # ← Must be here
        self.end_date_edit.setDisplayFormat("MM/dd/yyyy")
        self.end_date_edit.setDate(QDate.currentDate().addDays(1))

        # 2. Add them to your layout PROPERLY
        # Assuming you're using QVBoxLayout called rent_layout:
        self.rent_layout.addWidget(QLabel("Start Date:"))
        self.rent_layout.addWidget(self.start_date_edit)  # ← This adds to layout
        self.rent_layout.addWidget(QLabel("End Date:"))
        self.rent_layout.addWidget(self.end_date_edit)  # ← This adds to layout

        # 3. Ensure layout is set on the parent widget
        self.setLayout(self.rent_layout)  # If not already done



        self.calculate_rent_button = QPushButton("Calculate Rent")
        self.calculate_rent_button.clicked.connect(self.calculate_rent)
        self.rent_layout.addWidget(self.calculate_rent_button)

        self.rent_info_label = QLabel()
        self.rent_info_label.setWordWrap(True)
        self.rent_layout.addWidget(self.rent_info_label)

        self.confirm_rent_button = QPushButton("Confirm Rental")
        self.confirm_rent_button.clicked.connect(self.confirm_rental)
        self.confirm_rent_button.setEnabled(False)
        self.rent_layout.addWidget(self.confirm_rent_button)



        # Rental History Tab
        self.history_tab = QWidget()
        self.history_layout = QVBoxLayout()
        self.history_tab.setLayout(self.history_layout)

        self.view_history_button = QPushButton("View Rental History")
        self.view_history_button.clicked.connect(self.view_rental_history)
        self.history_layout.addWidget(self.view_history_button)

        # Return Car Tab
        self.return_tab = QWidget()
        self.return_layout = QVBoxLayout()
        self.return_tab.setLayout(self.return_layout)

        self.car_id_return_input = QLineEdit()
        self.car_id_return_input.setPlaceholderText("Enter Car ID to return")
        self.return_layout.addWidget(QLabel("Car ID:"))
        self.return_layout.addWidget(self.car_id_return_input)

        self.return_date_edit = QDateEdit()
        self.return_date_edit.setDate(QDate.currentDate())
        self.return_date_edit.setMinimumDate(QDate.currentDate())
        self.return_date_edit.setCalendarPopup(True)
        self.return_layout.addWidget(QLabel("Return Date:"))
        self.return_layout.addWidget(self.return_date_edit)

        self.return_button = QPushButton("Return Car")
        self.return_button.clicked.connect(self.return_car)
        self.return_layout.addWidget(self.return_button)

        self.tab_widget.addTab(self.garage_tab, "View Garage")
        self.tab_widget.addTab(self.rent_tab, "Rent Car")
        self.tab_widget.addTab(self.history_tab, "Rental History")
        self.tab_widget.addTab(self.return_tab, "Return Car")

        self.logout_button = QPushButton("Logout")
        self.logout_button.clicked.connect(self.logout)
        self.layout.addWidget(self.logout_button)

    def validate_dates(self):
        """Returns True if dates are valid, shows error otherwise"""
        if self.start_date_edit.date() < QDate.currentDate():
            QMessageBox.warning(self, "Error", "Start date cannot be in the past")
            return False

        if self.end_date_edit.date() <= self.start_date_edit.date():
            QMessageBox.warning(self, "Error", "End date must be after start date")
            return False

        return True



    def view_garage(self):
        car = Car()
        garage = car.show_garage()

        if not garage:
            QMessageBox.information(self, "Garage", "The garage is empty.")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Available Cars")
        dialog.setGeometry(200, 200, 800, 400)

        layout = QVBoxLayout()
        dialog.setLayout(layout)

        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(["Car ID", "Name", "Number Plate", "Seats", "Price/Day", "Status"])

        table.setRowCount(len(garage))
        for i, (car_id, details) in enumerate(garage.items()):
            table.setItem(i, 0, QTableWidgetItem(car_id))
            for j in range(5):
                table.setItem(i, j + 1, QTableWidgetItem(str(details[j])))

        layout.addWidget(table)
        dialog.exec()

    def calculate_rent(self):
        if not self.validate_dates():
            QMessageBox.warning(self,"Error","Only Future Dates allowed")
            return
        car_id = self.car_id_rent_input.text()

        if self.start_date_edit.date()<QDate.currentDate() or \
            self.end_date_edit.date()<QDate.currentDate():
            QMessageBox.warning(self,"Dates must be today or future")
            return

        start_date = self.start_date_edit.date().toString("yyyy-MM-dd")
        end_date = self.end_date_edit.date().toString("yyyy-MM-dd")



        if not car_id:
            QMessageBox.warning(self, "Error", "Please enter a Car ID!")
            return

        rental = Rental(user_id=self.user_id, car_id=car_id, start_date=start_date, end_date=end_date)

        if rental.user_active_rental(self.user_id):
            QMessageBox.warning(self, "Error", "You already have an active rental. Return the current car first.")
            return

        car = Car()
        garage = car.show_garage()

        if car_id not in garage:
            QMessageBox.warning(self, "Error", "Invalid Car ID!")
            return

        if garage[car_id][-1] == "Reserved":
            QMessageBox.warning(self, "Error", "This car is already reserved!")
            return

        success, rent, message = rental.calculate_rent()

        if success:
            self.rent_info_label.setText(message)
            self.current_rental = rental
            self.confirm_rent_button.setEnabled(True)
        else:
            QMessageBox.warning(self, "Error", message)



    def confirm_rental(self):
        if not self.validate_dates():
            QMessageBox.warning(self,"Error","Only future dates allowed")
            return
        if not hasattr(self, 'current_rental'):
            QMessageBox.warning(self,"Error","No Rental to confirm")
            return

        payment_dialog = PaymentDialog(self.current_rental.rental_amount,self)

        if payment_dialog.exec() == QDialog.DialogCode.Accepted:
            try:

            # Update car status to reserved
                car = Car()
                garage=car.show_garage()

                self.current_rental.save_rental()
                garage[self.current_rental.car_id][-1] = "Reserved"
                with open(car.filename, 'w') as f:
                    json.dump(garage, f, indent=4)

                # Show success message
                QMessageBox.information(
                    self,
                    "Rental Confirmed",
                    f"Car {self.current_rental.car_id} successfully rented!\n"
                    f"Rental ID: {self.current_rental.rental_id}\n"
                    f"Total Amount: Rs.{self.current_rental.rental_amount:.2f}"
                )

                # Reset the form
                self.rent_info_label.clear()
                self.car_id_rent_input.clear()
                self.confirm_rent_button.setEnabled(False)
                del self.current_rental

            except Exception as e:
                QMessageBox.critical(
                    self,
                    "Error",
                    f"Failed to complete rental:\n{str(e)}"
                )

        else:
            QMessageBox.information(self, "Cancelled", "Rental was not confirmed")


    def view_rental_history(self):
        rentals = Rental.show_user_rentals(self.user_id)

        if not rentals:
            QMessageBox.information(self, "Rental History", "No rentals found.")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Rental History")
        dialog.setGeometry(200, 200, 800, 400)

        layout = QVBoxLayout()
        dialog.setLayout(layout)

        table = QTableWidget()
        table.setColumnCount(6)
        table.setHorizontalHeaderLabels(["Rental ID", "Car ID", "Start Date", "End Date", "Amount", "Status"])

        table.setRowCount(len(rentals))
        for i, rental in enumerate(rentals):
            table.setItem(i, 0, QTableWidgetItem(rental["rental_id"]))
            table.setItem(i, 1, QTableWidgetItem(rental["car_id"]))
            table.setItem(i, 2, QTableWidgetItem(rental["start_date"]))
            table.setItem(i, 3, QTableWidgetItem(rental["end_date"]))
            table.setItem(i, 4, QTableWidgetItem(f"Rs.{rental['rental_amount']:.2f}"))
            table.setItem(i, 5, QTableWidgetItem(rental["rental status"]))
        layout.addWidget(table)
        dialog.exec()
    def return_car(self):
        if not self.validate_dates():
            QMessageBox.warning(self,"Error","Future dates only")
            return
        try:
            car_id=self.car_id_return_input.text()
            return_date=self.return_date_edit.date().toString("yyyy-MM-dd")

            if not car_id:
                QMessageBox.warning(self,"Error","Please enter a CaID!")
                return
            rental=Rental(user_id=self.user_id,car_id=car_id)

            try:
                with open(Rental.rental_file,"r") as f:
                    rentals=json.load(f)
            except (FileNotFoundError,json.decoder.JSONDecodeError):
                rentals=[]

            active_rental=None
            for rental_data in rentals:
                if rental_data['user_id']==self.user_id and rental_data["car_id"]==car_id and rental_data.get("rental status","active")=="active":
                    active_rental=rental_data
                    break
            if not active_rental:
                QMessageBox.warning(self,"Error","No Active rentals found")
                return
            planned_return=datetime.strptime(active_rental['end_date'],"%Y-%m-%d").date()
            actual_return = datetime.strptime(return_date, "%Y-%m-%d").date()
            late_days = (actual_return - planned_return).days
            fine = 0

            if late_days > 0:
                car = Car()
                garage = car.show_garage()
                if car_id in garage:
                    price_per_day = float(garage[car_id][3])
                    fine = price_per_day * late_days

                        # Show payment dialog for fine
                    payment_dialog = PaymentDialog(fine, self)
                    if payment_dialog.exec() != QDialog.DialogCode.Accepted:
                        QMessageBox.warning(self, "Error", "Fine payment failed. Cannot complete return.")
                        return

                # Update rental status
            for rental_data in rentals:
                if (rental_data['user_id'] == self.user_id and
                        rental_data['car_id'] == car_id and
                        rental_data.get('rental status', 'active') == 'active'):
                        rental_data['rental status'] = 'Returned'
                        rental_data['actual_return_date'] = return_date
                        if fine > 0:
                            rental_data['fine'] = fine
                        break

                # Save updated rentals
            try:
                 with open(Rental.rental_file, 'w') as f:
                    json.dump(rentals, f, indent=4)
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to save rental data: {str(e)}")
                return

                # Update car status in garage
            car = Car()
            if car.update_car_status(car_id, "Not reserved"):
                QMessageBox.information(self, "Success",
                                            f"Car {car_id} successfully returned!\n"
                                            f"{f'Late fee paid: Rs.{fine:.2f}' if fine > 0 else ''}")
                self.car_id_return_input.clear()
            else:
                QMessageBox.warning(self, "Error", "Car returned but failed to update garage status!")
        except Exception as e:
            print("Error",e)

    def logout(self):

        self.close()

        login_window=LoginWindow()
        login_window.show()

#this class manages the window appearence
class AppManager:
    def __init__(self):
        self.login_window = LoginWindow()
        self.login_window.admin_window = None
        self.login_window.user_window = None

    def run(self):
        self.login_window.show()

if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    manager = AppManager()
    manager.run()
    sys.exit(app.exec())










