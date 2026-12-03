"""
Bank Management System - Streamlit web UI
Run locally:  streamlit run bank_streamlit.py
Same data.json format as the console and Tkinter versions.
"""

import json
import os
import random
import string

import streamlit as st

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")
MAX_DEPOSIT = 10000

st.set_page_config(page_title="Bank Management System", page_icon="🏦")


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


def find_user(data, acc, pin):
    for u in data:
        if u["accountNo."] == acc.strip() and str(u["pin"]) == pin.strip():
            return u
    return None


def auth_inputs(prefix):
    acc = st.text_input("Account number", key=f"{prefix}_acc")
    pin = st.text_input("4-digit PIN", type="password", key=f"{prefix}_pin")
    return acc, pin


# ---------- pages ----------
def page_create(data):
    st.subheader("Create account")
    with st.form("create", clear_on_submit=True):
        name = st.text_input("Name")
        age = st.number_input("Age", min_value=0, max_value=120, step=1)
        contact = st.text_input("Contact (digits only)")
        email = st.text_input("Email ID")
        pin = st.text_input("PIN (4 digits)", type="password", max_chars=4)
        submitted = st.form_submit_button("Create Account")

    if not submitted:
        return
    if not name.strip() or not email.strip():
        st.error("Name and email are required.")
    elif age < 18:
        st.error("You must be 18 or older.")
    elif not contact.isdigit():
        st.error("Contact must be digits only.")
    elif not (pin.isdigit() and len(pin) == 4):
        st.error("PIN must be exactly 4 digits.")
    else:
        info = {
            "name": name.strip(),
            "age": int(age),
            "contact": int(contact),
            "email": email.strip(),
            "pin": int(pin),
            "accountNo.": generate_account_no(data),
            "balance": 0,
        }
        data.append(info)
        save_data(data)
        st.success("Bank account created successfully! Save your account number:")
        st.code(info["accountNo."])


def page_deposit(data):
    st.subheader("Deposit money")
    acc, pin = auth_inputs("dep")
    amount = st.number_input(f"Amount (max {MAX_DEPOSIT})", min_value=0, step=100, key="dep_amt")
    if st.button("Deposit"):
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
        elif amount <= 0 or amount > MAX_DEPOSIT:
            st.error(f"Amount must be between 1 and {MAX_DEPOSIT}.")
        else:
            user["balance"] += int(amount)
            save_data(data)
            st.success(f"Money deposited. New balance: {user['balance']}")


def page_withdraw(data):
    st.subheader("Withdraw money")
    acc, pin = auth_inputs("wd")
    amount = st.number_input("Amount", min_value=0, step=100, key="wd_amt")
    if st.button("Withdraw"):
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
        elif amount <= 0:
            st.error("Amount must be greater than 0.")
        elif user["balance"] < amount:
            st.error("Insufficient funds.")
        else:
            user["balance"] -= int(amount)
            save_data(data)
            st.success(f"Money withdrawn. New balance: {user['balance']}")


def page_details(data):
    st.subheader("Account details")
    acc, pin = auth_inputs("det")
    if st.button("Show Details"):
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
        else:
            st.metric("Balance", user["balance"])
            shown = {k: ("****" if k == "pin" else v) for k, v in user.items()}
            st.json(shown)


def page_update(data):
    st.subheader("Update details")
    st.caption("Leave a field empty to keep it unchanged. Account number and balance cannot be changed.")
    acc, pin = auth_inputs("upd")
    name = st.text_input("New name", key="upd_name")
    age = st.text_input("New age", key="upd_age")
    contact = st.text_input("New contact", key="upd_contact")
    email = st.text_input("New email", key="upd_email")
    new_pin = st.text_input("New PIN", type="password", max_chars=4, key="upd_newpin")

    if st.button("Update Details"):
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
            return
        changes = {}
        if name.strip():
            changes["name"] = name.strip()
        if email.strip():
            changes["email"] = email.strip()
        if age.strip():
            if not age.isdigit() or int(age) < 18:
                st.error("Age must be a number, 18 or older.")
                return
            changes["age"] = int(age)
        if contact.strip():
            if not contact.isdigit():
                st.error("Contact must be digits only.")
                return
            changes["contact"] = int(contact)
        if new_pin.strip():
            if not (new_pin.isdigit() and len(new_pin) == 4):
                st.error("PIN must be exactly 4 digits.")
                return
            changes["pin"] = int(new_pin)
        if not changes:
            st.info("No changes entered.")
            return
        user.update(changes)
        save_data(data)
        st.success("Details updated successfully.")


def page_delete(data):
    st.subheader("Delete account")
    acc, pin = auth_inputs("del")
    confirm = st.checkbox("I really want to delete my account", key="del_confirm")
    if st.button("Delete Account"):
        user = find_user(data, acc, pin)
        if not user:
            st.error("No such user exists.")
        elif not confirm:
            st.warning("Tick the confirmation box first.")
        else:
            data.remove(user)
            save_data(data)
            st.success("User deleted successfully.")


# ---------- main ----------
st.title("🏦 Bank Management System")

PAGES = {
    "Create account": page_create,
    "Deposit money": page_deposit,
    "Withdraw money": page_withdraw,
    "Show details": page_details,
    "Update details": page_update,
    "Delete account": page_delete,
}

choice = st.sidebar.radio("Menu", list(PAGES))
PAGES[choice](load_data())