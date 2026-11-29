
import re
import hashlib
import secrets
import hmac


# Temporary account storage.
# Accounts are lost when the application is restarted.
registered_accounts = {}


def valid_cspc_email(email):
    pattern = r"[A-Za-z0-9._%+-]+@my\.cspc\.edu\.ph"

    return bool(
        re.fullmatch(pattern, email.strip())
    )


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        100000
    ).hex()


def register_account(full_name, email, password, course, year_level):

    email = email.strip().lower()

    if not valid_cspc_email(email):
        return False, "Use your CSPC email (emailname@my.cspc.edu.ph)."

    if email in registered_accounts:
        return False, "This email is already registered."

    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    registered_accounts[email] = {
        "full_name": full_name.strip(),
        "password_hash": password_hash,
        "salt": salt,
        "course": course.strip(),
        "year_level": year_level.strip()
    }

    return True, "Account created successfully!"


def verify_login(email, password):

    email = email.strip().lower()

    if not valid_cspc_email(email):
        return False

    account = registered_accounts.get(email)

    if account is None:
        return False

    entered_hash = hash_password(
        password,
        account["salt"]
    )

    return hmac.compare_digest(
        account["password_hash"],
        entered_hash
    )
