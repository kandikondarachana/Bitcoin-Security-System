from datetime import datetime

from database import db


class User(db.Model):

    __tablename__ = "users"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    fullname = db.Column(
        db.String(120),
        nullable=False
    )

    username = db.Column(
        db.String(80),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(150),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    wallet_address = db.Column(
        db.String(255),
        unique=True,
        nullable=True
    )

    public_key = db.Column(
        db.Text,
        nullable=True
    )

    encrypted_private_key = db.Column(
        db.Text,
        nullable=True
    )

    balance = db.Column(
        db.Float,
        default=10.0,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


class Transaction(db.Model):

    __tablename__ = "transactions"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    transaction_hash = db.Column(
        db.String(128),
        unique=True,
        nullable=False
    )

    sender = db.Column(
        db.String(255),
        nullable=False
    )

    receiver = db.Column(
        db.String(255),
        nullable=False
    )

    amount = db.Column(
        db.Float,
        nullable=False
    )

    signature = db.Column(
        db.Text,
        nullable=False
    )

    public_key = db.Column(
        db.Text,
        nullable=False
    )

    status = db.Column(
        db.String(50),
        default="Confirmed"
    )

    timestamp = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )