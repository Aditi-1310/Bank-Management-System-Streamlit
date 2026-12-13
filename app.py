
import streamlit as st
from bank import Bank


# Page configuration
st.set_page_config(
    page_title="Bank Management System",
    page_icon="🏦",
    layout="centered"
)

bank = Bank()

# Session state
if "account" not in st.session_state:
    st.session_state.account = None


st.title("🏦 Bank Management System")
st.caption("A Python OOP based banking application")

# Sidebar navigation
st.sidebar.title("Navigation")

if st.session_state.account is None:

    choice = st.sidebar.radio(
        "Select an option",
        ["Login", "Create Account"]
    )

    # CREATE ACCOUNT
    if choice == "Create Account":

        st.header("Create New Account")

        with st.form("create_form"):

            name = st.text_input("Full Name")
            age = st.number_input(
                "Age", min_value=1, max_value=120, step=1
            )
            email = st.text_input("Email")
            pin = st.text_input(
                "Create 4-digit PIN",
                type="password",
                max_chars=4
            )

            submit = st.form_submit_button(
                "Create Account"
            )

            if submit:

                success, result = bank.create_account(
                    name, age, email, pin
                )

                if success:
                    st.success("Account created successfully!")
                    st.info(f"Your Account Number: {result}")
                    st.warning("Please save your account number.")
                else:
                    st.error(result)

    # LOGIN
    elif choice == "Login":

        st.header("Login to Your Account")

        with st.form("login_form"):

            account_no = st.text_input("Account Number")
            pin = st.text_input(
                "4-digit PIN",
                type="password",
                max_chars=4
            )

            login = st.form_submit_button("Login")

            if login:

                if not account_no.strip() or not pin:
                    st.error("Please enter account number and PIN.")

                elif not pin.isdigit() or len(pin) != 4:
                    st.error("PIN must contain exactly 4 digits.")

                else:
                    user = bank.authenticate(
                        account_no.strip(), pin
                    )

                    if user:
                        st.session_state.account = user["accountNo"]
                        st.rerun()
                    else:
                        st.error("Invalid account number or PIN.")


# LOGGED-IN DASHBOARD
else:

    account_no = st.session_state.account
    user = bank.get_details(account_no)

    if not user:
        st.session_state.account = None
        st.rerun()

    st.sidebar.success(f"Welcome, {user['name']}")

    page = st.sidebar.radio(
        "Banking Services",
        [
            "Dashboard",
            "Deposit Money",
            "Withdraw Money",
            "Account Details",
            "Update Details",
            "Delete Account"
        ]
    )

    if st.sidebar.button("Logout"):
        st.session_state.account = None
        st.rerun()

    # DASHBOARD
    if page == "Dashboard":

        st.header("Account Dashboard")

        st.metric(
            "Available Balance",
            f"₹ {user['balance']:,.2f}"
        )

        st.write("Account Number:", user["accountNo"])
        st.write("Account Holder:", user["name"])

    # DEPOSIT
    elif page == "Deposit Money":

        st.header("Deposit Money")

        with st.form("deposit_form"):

            amount = st.number_input(
                "Enter deposit amount",
                min_value=0.0,
                step=100.0
            )

            submit = st.form_submit_button("Deposit")

            if submit:

                success, result = bank.deposit(
                    account_no, amount
                )

                if success:
                    st.success("Money deposited successfully!")
                    st.metric("Updated Balance", f"₹ {result:,.2f}")
                else:
                    st.error(result)

    # WITHDRAW
    elif page == "Withdraw Money":

        st.header("Withdraw Money")

        with st.form("withdraw_form"):

            amount = st.number_input(
                "Enter withdrawal amount",
                min_value=0.0,
                step=100.0
            )

            submit = st.form_submit_button("Withdraw")

            if submit:

                success, result = bank.withdraw(
                    account_no, amount
                )

                if success:
                    st.success("Withdrawal successful!")
                    st.metric("Remaining Balance", f"₹ {result:,.2f}")
                else:
                    st.error(result)

    # ACCOUNT DETAILS
    elif page == "Account Details":

        st.header("Your Account Details")

        st.write("Name:", user["name"])
        st.write("Age:", user["age"])
        st.write("Email:", user["email"])
        st.write("Account Number:", user["accountNo"])
        st.write("Balance:", f"₹ {user['balance']:,.2f}")

    # UPDATE DETAILS
    elif page == "Update Details":

        st.header("Update Account Details")

        with st.form("update_form"):

            name = st.text_input(
                "New Name", value=user["name"]
            )

            email = st.text_input(
                "New Email", value=user["email"]
            )

            pin = st.text_input(
                "New PIN (leave empty to keep current PIN)",
                type="password",
                max_chars=4
            )

            submit = st.form_submit_button("Update Details")

            if submit:

                success, message = bank.update_details(
                    account_no, name, email, pin
                )

                if success:
                    st.success(message)
                else:
                    st.error(message)

    # DELETE ACCOUNT
    elif page == "Delete Account":

        st.header("Delete Bank Account")

        st.warning(
            "This action will permanently delete your account data."
        )

        confirm = st.checkbox(
            "I confirm that I want to delete my account."
        )

        if st.button("Delete Account", type="primary"):

            if confirm:

                success, message = bank.delete_account(account_no)

                if success:
                    st.session_state.account = None
                    st.success(message)
                    st.rerun()

                else:
                    st.error(message)

            else:
                st.error("Please confirm before deleting.")
