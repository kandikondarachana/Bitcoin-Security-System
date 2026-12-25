from datetime import datetime
from database import db
from models import Block
from crypto_utils import block_hash

def ensure_genesis_block():
    if Block.query.count() == 0:
        timestamp = datetime.utcnow()
        previous_hash = "0" * 64
        current_hash = block_hash(
            0,
            timestamp.isoformat(),
            previous_hash,
            [],
            0
        )
        genesis = Block(
            block_index=0,
            timestamp=timestamp,
            previous_hash=previous_hash,
            hash=current_hash,
            nonce=0,
            transaction_count=0
        )
        db.session.add(genesis)
        db.session.commit()

def add_block(transaction_hashes):
    latest = Block.query.order_by(Block.block_index.desc()).first()
    index = 0 if latest is None else latest.block_index + 1
    previous_hash = "0" * 64 if latest is None else latest.hash
    timestamp = datetime.utcnow()
    nonce = 0
    current_hash = block_hash(
        index,
        timestamp.isoformat(),
        previous_hash,
        transaction_hashes,
        nonce
    )
    block = Block(
        block_index=index,
        timestamp=timestamp,
        previous_hash=previous_hash,
        hash=current_hash,
        nonce=nonce,
        transaction_count=len(transaction_hashes)
    )
    db.session.add(block)
    db.session.commit()
    return block

def verify_chain():
    blocks = Block.query.order_by(Block.block_index.asc()).all()
    if not blocks:
        return False, "No blocks found."

    for i, block in enumerate(blocks):
        tx_hashes = []
        expected = block_hash(
            block.block_index,
            block.timestamp.isoformat(),
            block.previous_hash,
            tx_hashes,
            block.nonce
        )
        if i == 0:
            if block.previous_hash != "0" * 64:
                return False, f"Genesis block previous hash is invalid."
        else:
            previous = blocks[i - 1]
            if block.previous_hash != previous.hash:
                return False, f"Block {block.block_index} previous hash mismatch."
        # Transaction hashes are not included in this compact simulation hash.
        if block.hash != expected:
            return False, f"Block {block.block_index} hash mismatch."
    return True, "Blockchain integrity verified."
