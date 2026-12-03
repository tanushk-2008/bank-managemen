"""
Bank Management System - interactive desktop UI (Tkinter)
Run:  python bank_ui.py
Uses the same data.json format as your console program.
"""

import json
import os
import random
import string
import tkinter as tk
from tkinter import ttk, messagebox

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")
MAX_DEPOSIT = 10000


# ---------- data layer ----------
def load_data():
    try:
        with open(DB_FILE, "r") as fs:
            return json.load(fs)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_data(data):
    with open(DB_FILE, "w") as fs:
        json.dump(data, fs, indent=2)


def generate_account_no(existing):
    taken = {u["accountNo."] for u in existing}
    while True:
        chars = (
            random.choices(string.digits, k=3)
            + random.choices(string.ascii_letters, k=2)
            + random.choices("!@#$%^&*()", k=2)
        )
        random.shuffle(chars)
        acc = "".join(chars)
        if acc not in taken:
            return acc


# ---------- UI ----------
class BankApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bank Management System")
        self.geometry("560x540")
        self.minsize(520, 500)
        self.data = load_data()

        ttk.Style(self).theme_use("clam")
        ttk.Label(self, text="🏦 Bank Management System",
                  font=("Segoe UI", 16, "bold")).pack(pady=(12, 4))

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=12, pady=8)

        tabs = [
            ("Create", self.build_create),
            ("Deposit", self.build_deposit),
            ("Withdraw", self.build_withdraw),
            ("Details", self.build_details),
            ("Update", self.build_update),
            ("Delete", self.build_delete),
        ]
        for name, builder in tabs:
            frame = ttk.Frame(nb, padding=16)
            nb.add(frame, text=name)
            builder(frame)

        self.status = tk.StringVar(value="Ready")
        ttk.Label(self, textvariable=self.status, relief="sunken",
                  anchor="w", padding=4).pack(fill="x", side="bottom")

    # ----- helpers -----
    def field(self, parent, label, row, show=None):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=5)
        var = tk.StringVar()
        ttk.Entry(parent, textvariable=var, show=show or "", width=30)\
            .grid(row=row, column=1, sticky="ew", padx=(10, 0), pady=5)
        parent.columnconfigure(1, weight=1)
        return var

    def auth_fields(self, parent):
        acc = self.field(parent, "Account number", 0)
        pin = self.field(parent, "4-digit PIN", 1, show="•")
        return acc, pin

    def find_user(self, acc, pin):
        for u in self.data:
            if u["accountNo."] == acc.strip() and str(u["pin"]) == pin.strip():
                return u
        return None

    def authenticate(self, acc, pin):
        user = self.find_user(acc.get(), pin.get())
        if user is None:
            messagebox.showerror("Error", "No such user exists (check account number / PIN).")
            self.status.set("Authentication failed")
        return user

    def parse_amount(self, text, maximum=None):
        try:
            amount = int(text.strip())
        except ValueError:
            messagebox.showerror("Error", "Enter a valid whole number amount.")
            return None
        if amount <= 0:
            messagebox.showerror("Error", "Amount must be greater than 0.")
            return None
        if maximum and amount > maximum:
            messagebox.showerror("Error", f"Amount cannot exceed {maximum}.")
            return None
        return amount

    # ----- Create -----
    def build_create(self, f):
        self.c_name = self.field(f, "Name", 0)
        self.c_age = self.field(f, "Age", 1)
        self.c_contact = self.field(f, "Contact", 2)
        self.c_email = self.field(f, "Email ID", 3)
        self.c_pin = self.field(f, "PIN (4 digits)", 4, show="•")
        ttk.Button(f, text="Create Account", command=self.create_account)\
            .grid(row=5, column=0, columnspan=2, pady=14)

    def create_account(self):
        try:
            age = int(self.c_age.get())
            contact = int(self.c_contact.get())
            pin_text = self.c_pin.get().strip()
            pin = int(pin_text)
        except ValueError:
            messagebox.showerror("Error", "Age, contact and PIN must be numbers.")
            return
        name, email = self.c_name.get().strip(), self.c_email.get().strip()
        if not name or not email:
            messagebox.showerror("Error", "Name and email are required.")
            return
        if age < 18:
            messagebox.showerror("Error", "You must be 18 or older.")
            return
        if len(pin_text) != 4:
            messagebox.showerror("Error", "PIN must be exactly 4 digits.")
            return

        info = {
            "name": name, "age": age, "contact": contact, "email": email,
            "pin": pin, "accountNo.": generate_account_no(self.data), "balance": 0,
        }
        self.data.append(info)
        save_data(self.data)
        for v in (self.c_name, self.c_age, self.c_contact, self.c_email, self.c_pin):
            v.set("")
        self.status.set("Account created")
        messagebox.showinfo("Account created",
                            f"Your account number is:\n\n{info['accountNo.']}\n\nKeep it safe!")

    # ----- Deposit -----
    def build_deposit(self, f):
        self.d_acc, self.d_pin = self.auth_fields(f)
        self.d_amt = self.field(f, f"Amount (max {MAX_DEPOSIT})", 2)
        ttk.Button(f, text="Deposit", command=self.deposit)\
            .grid(row=3, column=0, columnspan=2, pady=14)

    def deposit(self):
        user = self.authenticate(self.d_acc, self.d_pin)
        if not user:
            return
        amount = self.parse_amount(self.d_amt.get(), MAX_DEPOSIT)
        if amount is None:
            return
        user["balance"] += amount
        save_data(self.data)
        self.d_amt.set("")
        self.status.set(f"Deposited {amount}. New balance: {user['balance']}")
        messagebox.showinfo("Success", f"Money deposited.\nBalance: {user['balance']}")

    # ----- Withdraw -----
    def build_withdraw(self, f):
        self.w_acc, self.w_pin = self.auth_fields(f)
        self.w_amt = self.field(f, "Amount", 2)
        ttk.Button(f, text="Withdraw", command=self.withdraw)\
            .grid(row=3, column=0, columnspan=2, pady=14)

    def withdraw(self):
        user = self.authenticate(self.w_acc, self.w_pin)
        if not user:
            return
        amount = self.parse_amount(self.w_amt.get())
        if amount is None:
            return
        if user["balance"] < amount:
            messagebox.showerror("Error", "Insufficient funds.")
            return
        user["balance"] -= amount
        save_data(self.data)
        self.w_amt.set("")
        self.status.set(f"Withdrew {amount}. New balance: {user['balance']}")
        messagebox.showinfo("Success", f"Money withdrawn.\nBalance: {user['balance']}")

    # ----- Details -----
    def build_details(self, f):
        self.s_acc, self.s_pin = self.auth_fields(f)
        ttk.Button(f, text="Show Details", command=self.show_details)\
            .grid(row=2, column=0, columnspan=2, pady=10)
        self.s_text = tk.Text(f, height=10, width=40, state="disabled",
                              font=("Consolas", 10))
        self.s_text.grid(row=3, column=0, columnspan=2, sticky="nsew")

    def show_details(self):
        user = self.authenticate(self.s_acc, self.s_pin)
        if not user:
            return
        lines = []
        for k, v in user.items():
            lines.append(f"{k:<12}: {'****' if k == 'pin' else v}")
        self.s_text.config(state="normal")
        self.s_text.delete("1.0", "end")
        self.s_text.insert("end", "\n".join(lines))
        self.s_text.config(state="disabled")
        self.status.set("Details loaded")

    # ----- Update -----
    def build_update(self, f):
        self.u_acc, self.u_pin = self.auth_fields(f)
        ttk.Label(f, text="Leave a field empty to keep it unchanged.\n"
                          "Account number and balance cannot be changed.",
                  foreground="gray").grid(row=2, column=0, columnspan=2, pady=6)
        self.u_name = self.field(f, "New name", 3)
        self.u_age = self.field(f, "New age", 4)
        self.u_contact = self.field(f, "New contact", 5)
        self.u_email = self.field(f, "New email", 6)
        self.u_newpin = self.field(f, "New PIN", 7, show="•")
        ttk.Button(f, text="Update Details", command=self.update_details)\
            .grid(row=8, column=0, columnspan=2, pady=12)

    def update_details(self):
        user = self.authenticate(self.u_acc, self.u_pin)
        if not user:
            return
        changes = {}
        try:
            if self.u_name.get().strip():
                changes["name"] = self.u_name.get().strip()
            if self.u_email.get().strip():
                changes["email"] = self.u_email.get().strip()
            if self.u_age.get().strip():
                changes["age"] = int(self.u_age.get())
            if self.u_contact.get().strip():
                changes["contact"] = int(self.u_contact.get())
            if self.u_newpin.get().strip():
                if len(self.u_newpin.get().strip()) != 4:
                    messagebox.showerror("Error", "PIN must be exactly 4 digits.")
                    return
                changes["pin"] = int(self.u_newpin.get())
        except ValueError:
            messagebox.showerror("Error", "Age, contact and PIN must be numbers.")
            return
        if "age" in changes and changes["age"] < 18:
            messagebox.showerror("Error", "Age must be 18 or older.")
            return
        if not changes:
            messagebox.showinfo("Nothing to update", "No changes entered.")
            return
        user.update(changes)
        save_data(self.data)
        for v in (self.u_name, self.u_age, self.u_contact, self.u_email, self.u_newpin):
            v.set("")
        self.status.set("Details updated")
        messagebox.showinfo("Success", "Details updated successfully.")

    # ----- Delete -----
    def build_delete(self, f):
        self.x_acc, self.x_pin = self.auth_fields(f)
        ttk.Button(f, text="Delete Account", command=self.delete_user)\
            .grid(row=2, column=0, columnspan=2, pady=14)

    def delete_user(self):
        user = self.authenticate(self.x_acc, self.x_pin)
        if not user:
            return
        if messagebox.askyesno("Confirm", "Do you really want to delete your account?"):
            self.data.remove(user)
            save_data(self.data)
            self.x_acc.set("")
            self.x_pin.set("")
            self.status.set("Account deleted")
            messagebox.showinfo("Done", "User deleted successfully.")


if __name__ == "__main__":
    BankApp().mainloop()