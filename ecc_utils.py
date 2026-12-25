import base64
import hashlib
import os

from cryptography.fernet import Fernet
from ecdsa import (
    SECP256k1,
    SigningKey,
    VerifyingKey,
    BadSignatureError
)


CURVE = SECP256k1


def generate_key_pair():

    private_key = SigningKey.generate(
        curve=CURVE
    )

    public_key = private_key.get_verifying_key()

    private_hex = private_key.to_string().hex()

    public_hex = public_key.to_string(
        encoding="compressed"
    ).hex()

    return private_hex, public_hex


def public_key_to_address(public_key_hex):

    public_key_bytes = bytes.fromhex(
        public_key_hex
    )

    sha256_hash = hashlib.sha256(
        public_key_bytes
    ).digest()

    try:

        ripemd160 = hashlib.new(
            "ripemd160"
        )

        ripemd160.update(
            sha256_hash
        )

        public_key_hash = ripemd160.digest()

    except ValueError:

        public_key_hash = hashlib.sha256(
            sha256_hash
        ).digest()[:20]

    versioned_payload = (
        b"\x00" + public_key_hash
    )

    checksum = hashlib.sha256(
        hashlib.sha256(
            versioned_payload
        ).digest()
    ).digest()[:4]

    address_bytes = (
        versioned_payload + checksum
    )

    return base58_encode(
        address_bytes
    )


def base58_encode(data):

    alphabet = (
        "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    )

    number = int.from_bytes(
        data,
        "big"
    )

    result = ""

    while number > 0:

        number, remainder = divmod(
            number,
            58
        )

        result = (
            alphabet[remainder]
            + result
        )

    leading_zeroes = len(data) - len(
        data.lstrip(b"\x00")
    )

    return (
        "1" * leading_zeroes
        + result
    )


def encrypt_private_key(
    private_key_hex,
    encryption_key
):

    cipher = Fernet(
        encryption_key
    )

    encrypted = cipher.encrypt(
        private_key_hex.encode()
    )

    return encrypted.decode()


def decrypt_private_key(
    encrypted_private_key,
    encryption_key
):

    cipher = Fernet(
        encryption_key
    )

    decrypted = cipher.decrypt(
        encrypted_private_key.encode()
    )

    return decrypted.decode()


def create_encryption_key(secret_key):

    digest = hashlib.sha256(
        secret_key.encode()
    ).digest()

    return base64.urlsafe_b64encode(
        digest
    )


def sign_transaction(
    private_key_hex,
    transaction_data
):

    private_key = SigningKey.from_string(
        bytes.fromhex(private_key_hex),
        curve=CURVE
    )

    message_hash = hashlib.sha256(
        transaction_data.encode()
    ).digest()

    signature = private_key.sign_digest(
        message_hash
    )

    return signature.hex()


def verify_transaction_signature(
    public_key_hex,
    transaction_data,
    signature_hex
):

    try:

        public_key = VerifyingKey.from_string(
            bytes.fromhex(public_key_hex),
            curve=CURVE
        )

        message_hash = hashlib.sha256(
            transaction_data.encode()
        ).digest()

        signature = bytes.fromhex(
            signature_hex
        )

        return public_key.verify_digest(
            signature,
            message_hash
        )

    except BadSignatureError:

        return False

    except Exception:

        return False


def create_transaction_hash(
    sender,
    receiver,
    amount,
    timestamp
):

    transaction_data = (
        f"{sender}|"
        f"{receiver}|"
        f"{amount:.8f}|"
        f"{timestamp}"
    )

    return hashlib.sha256(
        transaction_data.encode()
    ).hexdigest()


def validate_wallet_address(address):

    if not address:

        return False

    if not address.startswith("1"):

        return False

    if len(address) < 26:

        return False

    if len(address) > 40:

        return False

    return True