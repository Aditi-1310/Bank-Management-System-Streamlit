
import json
import random
import string
import hashlib
from pathlib import Path


class Bank:

    database = Path(__file__).parent / "data.json"

    def __init__(self):
        self.data = []
        self.load_data()

    def load_data(self):
        if self.database.exists():
            try:
                with open(self.database, "r") as file:
                    self.data = json.load(file)
            except (json.JSONDecodeError, OSError):
                self.data = []
        else:
            self.save_data()

    def save_data(self):
        with open(self.database, "w") as file:
            json.dump(self.data, file, indent=4)

    @staticmethod
    def hash_pin(pin):
        return hashlib.sha256(pin.encode()).hexdigest()

    @staticmethod
    def generate_account():
        letters = ''.join(
            random.choices(string.ascii_uppercase, k=3)
        )
        numbers = ''.join(
            random.choices(string.digits, k=3)
        )
        return letters + numbers

    def create_account(self, name, age, email, pin):

        name = name.strip()
        email = email.strip()

        if not name or not email:
            return False, "Name and email are required."

        if age < 18:
            return False, "You must be 18 or older."

        if not pin.isdigit() or len(pin) != 4:
            return False, "PIN must contain exactly 4 digits."

        account_no = self.generate_account()

        while any(
            user["accountNo"] == account_no
            for user in self.data
        ):
            account_no = self.generate_account()

        info = {
            "name": name,
            "age": age,
            "email": email,
            "pin": self.hash_pin(pin),
            "accountNo": account_no,
            "balance": 0
        }

        self.data.append(info)
        self.save_data()

        return True, account_no

    def authenticate(self, account_no, pin):

        hashed_pin = self.hash_pin(pin)

        for user in self.data:
            if (
                user["accountNo"] == account_no
                and user["pin"] == hashed_pin
            ):
                return user

        return None

    def deposit(self, account_no, amount):

        user = next(
            (u for u in self.data if u["accountNo"] == account_no),
            None
        )

        if not user:
            return False, "Account not found."

        if amount <= 0:
            return False, "Enter a valid amount."

        user["balance"] += amount
        self.save_data()

        return True, user["balance"]

    def withdraw(self, account_no, amount):

        user = next(
            (u for u in self.data if u["accountNo"] == account_no),
            None
        )

        if not user:
            return False, "Account not found."

        if amount <= 0:
            return False, "Enter a valid amount."

        if amount > user["balance"]:
            return False, "Insufficient balance."

        user["balance"] -= amount
        self.save_data()

        return True, user["balance"]

    def get_details(self, account_no):

        return next(
            (u for u in self.data if u["accountNo"] == account_no),
            None
        )

    def update_details(self, account_no, name, email, pin):

        user = self.get_details(account_no)

        if not user:
            return False, "Account not found."

        if not name.strip() or not email.strip():
            return False, "Name and email cannot be empty."

        if pin and (not pin.isdigit() or len(pin) != 4):
            return False, "PIN must contain exactly 4 digits."

        user["name"] = name.strip()
        user["email"] = email.strip()

        if pin:
            user["pin"] = self.hash_pin(pin)

        self.save_data()

        return True, "Account details updated successfully."

    def delete_account(self, account_no):

        user = self.get_details(account_no)

        if not user:
            return False, "Account not found."

        self.data.remove(user)
        self.save_data()

        return True, "Account deleted successfully."
