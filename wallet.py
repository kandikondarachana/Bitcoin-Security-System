from crypto_utils import (
    generate_key_pair,
    encrypt_private_key,
    wallet_address_from_public_key,
)

def create_wallet():
    private_key, public_key = generate_key_pair()
    address = wallet_address_from_public_key(public_key)
    return {
        "private_key": private_key,
        "public_key": public_key,
        "address": address,
        "encrypted_private_key": encrypt_private_key(private_key),
    }
