import os
from datetime import datetime

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import db

from models import (
    User,
    Transaction
)

from ecc_utils import (
    generate_key_pair,
    public_key_to_address,
    encrypt_private_key,
    decrypt_private_key,
    create_encryption_key,
    sign_transaction,
    verify_transaction_signature,
    create_transaction_hash,
    validate_wallet_address
)


app = Flask(__name__)


app.config["SECRET_KEY"] = os.environ.get(
    "ECC_SECRET_KEY",
    "ecc-bitcoin-security-project-secret-key"
)


BASE_DIR = os.path.abspath(
    os.path.dirname(__file__)
)


DATABASE_DIR = os.path.join(
    BASE_DIR,
    "database"
)


os.makedirs(
    DATABASE_DIR,
    exist_ok=True
)


DATABASE_PATH = os.path.join(
    DATABASE_DIR,
    "bitcoin.db"
)


app.config["SQLALCHEMY_DATABASE_URI"] = (
    "sqlite:///"
    + DATABASE_PATH
)


app.config[
    "SQLALCHEMY_TRACK_MODIFICATIONS"
] = False


# ------------------------------------------------------------
# REGISTER THE SINGLE SQLALCHEMY INSTANCE
# ------------------------------------------------------------

db.init_app(app)


# ------------------------------------------------------------
# CREATE DATABASE TABLES
# ------------------------------------------------------------

with app.app_context():

    db.create_all()


# ============================================================
# HOME
# ============================================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# ============================================================
# LOGIN
# ============================================================

@app.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if request.method == "POST":

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        if not email or not password:

            flash(
                "Please enter email and password."
            )

            return redirect(
                url_for("login")
            )


        user = User.query.filter_by(
            email=email
        ).first()


        if user is None:

            flash(
                "Invalid email or password."
            )

            return redirect(
                url_for("login")
            )


        if not check_password_hash(
            user.password_hash,
            password
        ):

            flash(
                "Invalid email or password."
            )

            return redirect(
                url_for("login")
            )


        session.clear()

        session["user_id"] = user.id

        session["username"] = user.username

        return redirect(
            url_for("dashboard")
        )


    return render_template(
        "login.html"
    )


# ============================================================
# REGISTER
# ============================================================

@app.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if request.method == "POST":

        fullname = request.form.get(
            "fullname",
            request.form.get(
                "full_name",
                ""
            )
        ).strip()


        username = request.form.get(
            "username",
            ""
        ).strip()


        email = request.form.get(
            "email",
            ""
        ).strip().lower()


        password = request.form.get(
            "password",
            ""
        )


        confirm_password = request.form.get(
            "confirm_password",
            ""
        )


        if (
            not fullname
            or not username
            or not email
            or not password
        ):

            flash(
                "Please fill all required fields."
            )

            return redirect(
                url_for("register")
            )


        if (
            confirm_password
            and password != confirm_password
        ):

            flash(
                "Passwords do not match."
            )

            return redirect(
                url_for("register")
            )


        existing_email = User.query.filter_by(
            email=email
        ).first()


        if existing_email:

            flash(
                "Email already exists."
            )

            return redirect(
                url_for("register")
            )


        existing_username = User.query.filter_by(
            username=username
        ).first()


        if existing_username:

            flash(
                "Username already exists."
            )

            return redirect(
                url_for("register")
            )


        # ----------------------------------------------------
        # GENERATE ECC WALLET
        # ----------------------------------------------------

        private_key, public_key = (
            generate_key_pair()
        )


        wallet_address = (
            public_key_to_address(
                public_key
            )
        )


        encryption_key = (
            create_encryption_key(
                app.config["SECRET_KEY"]
            )
        )


        encrypted_private_key = (
            encrypt_private_key(
                private_key,
                encryption_key
            )
        )


        # ----------------------------------------------------
        # HASH PASSWORD
        # ----------------------------------------------------

        password_hash = (
            generate_password_hash(
                password
            )
        )


        # ----------------------------------------------------
        # CREATE USER
        # ----------------------------------------------------

        user = User(

            fullname=fullname,

            username=username,

            email=email,

            password_hash=password_hash,

            wallet_address=wallet_address,

            public_key=public_key,

            encrypted_private_key=(
                encrypted_private_key
            ),

            balance=10.0

        )


        db.session.add(user)

        db.session.commit()


        flash(
            "Registration successful. Your ECC wallet has been generated."
        )


        return redirect(
            url_for("login")
        )


    return render_template(
        "register.html"
    )


# ============================================================
# DASHBOARD
# ============================================================

@app.route("/dashboard")
def dashboard():

    user_id = session.get(
        "user_id"
    )


    if not user_id:

        return redirect(
            url_for("login")
        )


    user = db.session.get(
        User,
        user_id
    )


    if user is None:

        session.clear()

        return redirect(
            url_for("login")
        )


    transactions = []


    if user.wallet_address:

        transactions = Transaction.query.filter(
            (
                Transaction.sender
                == user.wallet_address
            )
            |
            (
                Transaction.receiver
                == user.wallet_address
            )
        ).order_by(
            Transaction.timestamp.desc()
        ).limit(5).all()


    transaction_count = 0


    if user.wallet_address:

        transaction_count = Transaction.query.filter(
            (
                Transaction.sender
                == user.wallet_address
            )
            |
            (
                Transaction.receiver
                == user.wallet_address
            )
        ).count()


    return render_template(
        "dashboard.html",
        user=user,
        recent_transactions=transactions,
        transaction_count=transaction_count
    )


# ============================================================
# WALLET
# ============================================================

@app.route("/wallet")
def wallet():

    user_id = session.get(
        "user_id"
    )


    if not user_id:

        return redirect(
            url_for("login")
        )


    user = db.session.get(
        User,
        user_id
    )


    if user is None:

        session.clear()

        return redirect(
            url_for("login")
        )


    return render_template(
        "wallet.html",
        user=user
    )


# ============================================================
# SEND BITCOIN
# ============================================================

@app.route(
    "/send",
    methods=["GET", "POST"]
)
def send():

    user_id = session.get(
        "user_id"
    )


    if not user_id:

        return redirect(
            url_for("login")
        )


    user = db.session.get(
        User,
        user_id
    )


    if user is None:

        session.clear()

        return redirect(
            url_for("login")
        )


    if request.method == "GET":

        return render_template(
            "send.html",
            user=user
        )


    receiver = request.form.get(
        "receiver",
        request.form.get(
            "receiver_address",
            ""
        )
    ).strip()


    amount_text = request.form.get(
        "amount",
        ""
    ).strip()


    # --------------------------------------------------------
    # VALIDATE RECEIVER
    # --------------------------------------------------------

    if not receiver:

        flash(
            "Please enter receiver wallet address."
        )

        return redirect(
            url_for("send")
        )


    if not validate_wallet_address(
        receiver
    ):

        flash(
            "Invalid Bitcoin wallet address."
        )

        return redirect(
            url_for("send")
        )


    # --------------------------------------------------------
    # VALIDATE AMOUNT
    # --------------------------------------------------------

    try:

        amount = float(
            amount_text
        )

    except (ValueError, TypeError):

        flash(
            "Please enter a valid BTC amount."
        )

        return redirect(
            url_for("send")
        )


    if amount <= 0:

        flash(
            "Amount must be greater than zero."
        )

        return redirect(
            url_for("send")
        )


    if amount > user.balance:

        flash(
            "Insufficient Bitcoin balance."
        )

        return redirect(
            url_for("send")
        )


    if receiver == user.wallet_address:

        flash(
            "You cannot send Bitcoin to your own wallet."
        )

        return redirect(
            url_for("send")
        )


    # --------------------------------------------------------
    # FIND RECEIVER
    # --------------------------------------------------------

    receiver_user = User.query.filter_by(
        wallet_address=receiver
    ).first()


    if receiver_user is None:

        flash(
            "Receiver wallet is not registered in this project."
        )

        return redirect(
            url_for("send")
        )


    # --------------------------------------------------------
    # TIMESTAMP
    # --------------------------------------------------------

    timestamp = datetime.utcnow()


    # --------------------------------------------------------
    # TRANSACTION DATA
    # --------------------------------------------------------

    transaction_data = (
        f"{user.wallet_address}|"
        f"{receiver}|"
        f"{amount:.8f}|"
        f"{timestamp.isoformat()}"
    )


    # --------------------------------------------------------
    # DECRYPT PRIVATE KEY
    # --------------------------------------------------------

    try:

        encryption_key = (
            create_encryption_key(
                app.config["SECRET_KEY"]
            )
        )


        private_key = (
            decrypt_private_key(
                user.encrypted_private_key,
                encryption_key
            )
        )

    except Exception:

        db.session.rollback()

        flash(
            "Unable to access ECC wallet."
        )

        return redirect(
            url_for("send")
        )


    # --------------------------------------------------------
    # SIGN TRANSACTION
    # --------------------------------------------------------

    try:

        signature = sign_transaction(
            private_key,
            transaction_data
        )

    except Exception:

        db.session.rollback()

        flash(
            "ECC transaction signing failed."
        )

        return redirect(
            url_for("send")
        )


    # --------------------------------------------------------
    # VERIFY SIGNATURE
    # --------------------------------------------------------

    verified = verify_transaction_signature(
        user.public_key,
        transaction_data,
        signature
    )


    if not verified:

        flash(
            "ECC signature verification failed."
        )

        return redirect(
            url_for("send")
        )


    # --------------------------------------------------------
    # CREATE TRANSACTION HASH
    # --------------------------------------------------------

    transaction_hash = create_transaction_hash(
        user.wallet_address,
        receiver,
        amount,
        timestamp.isoformat()
    )


    # --------------------------------------------------------
    # UPDATE BALANCES
    # --------------------------------------------------------

    user.balance -= amount

    receiver_user.balance += amount


    # --------------------------------------------------------
    # CREATE TRANSACTION
    # --------------------------------------------------------

    transaction = Transaction(

        transaction_hash=transaction_hash,

        sender=user.wallet_address,

        receiver=receiver,

        amount=amount,

        signature=signature,

        public_key=user.public_key,

        status="Confirmed",

        timestamp=timestamp

    )


    db.session.add(
        transaction
    )


    try:

        db.session.commit()

    except Exception:

        db.session.rollback()

        flash(
            "Transaction could not be saved."
        )

        return redirect(
            url_for("send")
        )


    return render_template(
        "transaction_success.html",
        user=user,
        transaction=transaction
    )


# ============================================================
# HISTORY
# ============================================================

@app.route("/history")
def history():

    user_id = session.get(
        "user_id"
    )


    if not user_id:

        return redirect(
            url_for("login")
        )


    user = db.session.get(
        User,
        user_id
    )


    if user is None:

        session.clear()

        return redirect(
            url_for("login")
        )


    transactions = []


    if user.wallet_address:

        transactions = Transaction.query.filter(
            (
                Transaction.sender
                == user.wallet_address
            )
            |
            (
                Transaction.receiver
                == user.wallet_address
            )
        ).order_by(
            Transaction.timestamp.desc()
        ).all()


    return render_template(
        "history.html",
        user=user,
        transactions=transactions
    )


# ============================================================
# BLOCKCHAIN
# ============================================================

@app.route("/blockchain")
def blockchain():

    user_id = session.get(
        "user_id"
    )


    if not user_id:

        return redirect(
            url_for("login")
        )


    user = db.session.get(
        User,
        user_id
    )


    if user is None:

        session.clear()

        return redirect(
            url_for("login")
        )


    transactions = Transaction.query.order_by(
        Transaction.timestamp.desc()
    ).all()


    return render_template(
        "blockchain.html",
        user=user,
        transactions=transactions
    )


# ============================================================
# BLOCKCHAIN EXPLORER
# ============================================================

@app.route(
    "/blockchain-explorer"
)
def blockchain_explorer():

    return redirect(
        url_for("blockchain")
    )


# ============================================================
# TRANSACTION HISTORY
# ============================================================

@app.route(
    "/transaction-history"
)
def transaction_history():

    return redirect(
        url_for("history")
    )


# ============================================================
# TRANSACTION TAMPERING DETECTION SIMULATOR
# ============================================================
@app.route("/transaction/<int:transaction_id>/tamper", methods=["GET", "POST"])
def transaction_tamper(transaction_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    user = db.session.get(User, user_id)
    if user is None:
        session.clear()
        return redirect(url_for("login"))

    transaction = db.session.get(Transaction, transaction_id)
    if transaction is None:
        flash("Transaction was not found.")
        return redirect(url_for("history"))

    if transaction.sender != user.wallet_address and transaction.receiver != user.wallet_address:
        flash("You are not authorized to inspect this transaction.")
        return redirect(url_for("history"))

    original_data = (
        f"{transaction.sender}|{transaction.receiver}|"
        f"{transaction.amount:.8f}|{transaction.timestamp.isoformat()}"
    )
    original_valid = verify_transaction_signature(
        transaction.public_key, original_data, transaction.signature
    )

    altered_receiver = transaction.receiver + "-TAMPERED"
    altered_data = (
        f"{transaction.sender}|{altered_receiver}|"
        f"{transaction.amount:.8f}|{transaction.timestamp.isoformat()}"
    )
    altered_hash = create_transaction_hash(
        transaction.sender, altered_receiver, transaction.amount,
        transaction.timestamp.isoformat()
    )
    altered_valid = verify_transaction_signature(
        transaction.public_key, altered_data, transaction.signature
    )

    return render_template(
        "tamper.html", user=user, transaction=transaction,
        original_valid=original_valid, altered_receiver=altered_receiver,
        altered_hash=altered_hash, altered_valid=altered_valid
    )


# ============================================================
# WALLET SECURITY SCORE
# ============================================================
@app.route("/wallet/security-score")
def wallet_security_score():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    user = db.session.get(User, user_id)
    if user is None:
        session.clear()
        return redirect(url_for("login"))

    sent_transactions = Transaction.query.filter_by(sender=user.wallet_address).all()
    verified_count = 0
    for tx in sent_transactions:
        data = (
            f"{tx.sender}|{tx.receiver}|{tx.amount:.8f}|"
            f"{tx.timestamp.isoformat()}"
        )
        if verify_transaction_signature(tx.public_key, data, tx.signature):
            verified_count += 1

    checks = [
        ("ECC public/private key pair and wallet address generated", bool(user.public_key and user.wallet_address), 20),
        ("Public key is available for signature verification", bool(user.public_key), 20),
        ("Private key is encrypted in local database", bool(user.encrypted_private_key), 20),
        ("At least one transaction signature successfully verified", verified_count > 0, 20),
        ("Signed transaction integrity test available", verified_count > 0, 20),
    ]
    score = sum(points for _label, passed, points in checks if passed)
    level = "High" if score >= 80 else "Medium" if score >= 50 else "Low"

    return render_template(
        "security_score.html", user=user, checks=checks,
        score=score, level=level, verified_count=verified_count
    )


# ============================================================
# PROFILE
# ============================================================

@app.route("/profile")
def profile():

    user_id = session.get(
        "user_id"
    )


    if not user_id:

        return redirect(
            url_for("login")
        )


    user = db.session.get(
        User,
        user_id
    )


    if user is None:

        session.clear()

        return redirect(
            url_for("login")
        )


    return render_template(
        "profile.html",
        user=user
    )


# ============================================================
# SETTINGS
# ============================================================

@app.route("/settings")
def settings():

    user_id = session.get(
        "user_id"
    )


    if not user_id:

        return redirect(
            url_for("login")
        )


    user = db.session.get(
        User,
        user_id
    )


    if user is None:

        session.clear()

        return redirect(
            url_for("login")
        )


    return render_template(
        "settings.html",
        user=user
    )


# ============================================================
# LOGOUT
# ============================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("home")
    )


# ============================================================
# 404
# ============================================================

@app.errorhandler(404)
def page_not_found(error):

    return render_template(
        "index.html"
    ), 404


# ============================================================
# 500
# ============================================================

@app.errorhandler(500)
def internal_server_error(error):

    db.session.rollback()

    return """
    <h1>Internal Server Error</h1>
    <p>Please check the Flask terminal for the actual error.</p>
    """, 500


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )