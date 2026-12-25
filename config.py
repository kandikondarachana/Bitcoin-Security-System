import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "ecc-bitcoin-demo-secret-key-change-me")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "database", "bitcoin.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WALLET_ENCRYPTION_KEY = os.environ.get(
        "WALLET_ENCRYPTION_KEY",
        "0Mr2CuPpWho3fKyThHEubNORJdB7EZqsYE3L-1ApQuw="
    )
