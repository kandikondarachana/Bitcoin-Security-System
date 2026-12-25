import base64
import hashlib
import json
from cryptography.fernet import Fernet
from ecdsa import SigningKey, VerifyingKey, SECP256k1, BadSignatureError
from config import Config

def get_fernet():
    return Fernet(Config.WALLET_ENCRYPTION_KEY.encode())

def generate_key_pair():
    signing_key = SigningKey.generate(curve=SECP256k1)
    verifying_key = signing_key.get_verifying_key()
    private_key = signing_key.to_string()
    public_key = verifying_key.to_string("compressed")
    return private_key, public_key

def encrypt_private_key(private_key):
    return get_fernet().encrypt(private_key).decode()

def decrypt_private_key(encrypted_private_key):
    return get_fernet().decrypt(encrypted_private_key.encode())

def wallet_address_from_public_key(public_key):
    sha = hashlib.sha256(public_key).digest()
    ripe = hashlib.new("ripemd160", sha).digest()
    payload = b"\x00" + ripe
    checksum = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    return base58_encode(payload + checksum)

def base58_encode(data):
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    number = int.from_bytes(data, "big")
    result = ""
    while number:
        number, remainder = divmod(number, 58)
        result = alphabet[remainder] + result
    padding = len(data) - len(data.lstrip(b"\x00"))
    return "1" * padding + (result or "1")

def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def transaction_payload(sender, receiver, amount, timestamp):
    return f"{sender}|{receiver}|{amount:.8f}|{timestamp}"

def sign_transaction(private_key, payload):
    signing_key = SigningKey.from_string(private_key, curve=SECP256k1)
    signature = signing_key.sign_deterministic(
        payload.encode("utf-8"),
        hashfunc=hashlib.sha256
    )
    return base64.b64encode(signature).decode()

def verify_signature(public_key, payload, signature):
    try:
        verifying_key = VerifyingKey.from_string(
            public_key, curve=SECP256k1
        )
        return verifying_key.verify(
            base64.b64decode(signature),
            payload.encode("utf-8"),
            hashfunc=hashlib.sha256
        )
    except (BadSignatureError, ValueError, TypeError):
        return False

def create_transaction_hash(payload):
    return sha256_text(payload)

def block_hash(block_index, timestamp, previous_hash, transaction_hashes, nonce):
    raw = json.dumps({
        "block_index": block_index,
        "timestamp": timestamp,
        "previous_hash": previous_hash,
        "transactions": transaction_hashes,
        "nonce": nonce
    }, sort_keys=True)
    return sha256_text(raw)
