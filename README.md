<<<<<<< HEAD
# Bitcoin-Security-System
=======
# ECC-Based Bitcoin Security Web Application

Educational Flask web application demonstrating:
- ECC secp256k1 wallet key generation
- SHA-256 transaction hashing
- ECDSA signing and verification
- Simulated Bitcoin balances
- Simulated blockchain blocks
- User authentication
- SQLite database

## Important
This is an academic simulation. It does not connect to the Bitcoin network and does not handle real BTC.

## Run

1. Install Python 3.10+.
2. Open a terminal in this folder.
3. Create a virtual environment (recommended):
   `python -m venv venv`
4. Activate it:
   Windows: `venv\Scripts\activate`
5. Install:
   `pip install -r requirements.txt`
6. Start:
   `python app.py`
7. Open:
   `http://127.0.0.1:5000/`

## Demo flow

Register two users. Each user receives a simulated starting balance of 10 BTC. Copy the second user's wallet address, log in as the first user, open Send, paste the address, enter an amount, and submit. The system hashes and signs the transaction, verifies the ECDSA signature, updates balances, stores the transaction, and creates a blockchain block.

## Project phases

Phase 1: Project setup
Phase 2: Frontend
Phase 3: Frontend integration
Phase 4: Backend, database and authentication
Phase 5: ECC, SHA-256 and ECDSA
Phase 6: Blockchain and transaction integration
Phase 7: Testing and documentation
>>>>>>> e4a42dc (Initial Bitcoin Security System upload)
