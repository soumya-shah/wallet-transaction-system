
import logging

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.core.security import get_current_user

from app.models.user import User
from app.models.wallet import Wallet
from app.models.transaction import Transaction

from app.schemas.wallet import WalletResponse
from app.schemas.transaction import (
    AddMoneyRequest,
    TransferRequest,
    TransactionResponse
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/wallet",
    tags=["wallet"]
)


# --------------------------------------------------
# Helper function: Find transaction using idempotency key
# --------------------------------------------------

def get_existing_transaction(db, user_id, idempotency_key):
    return (
        db.query(Transaction)
        .filter(
            Transaction.initiated_by == user_id,
            Transaction.idempotency_key == idempotency_key
        )
        .with_for_update()
        .first()
    )


# --------------------------------------------------
# Helper function: Prepare transaction response
# --------------------------------------------------

def prepare_transaction_response(transaction):
    return TransactionResponse.model_validate(
        transaction
    ).model_dump()


# --------------------------------------------------
# 1. GET MY WALLET
# --------------------------------------------------

@router.get("/me", response_model=WalletResponse)
def get_wallet(
    db: Session = Depends(get_db),
    authenticated_user: User = Depends(get_current_user)
):
    user_wallet = (
        db.query(Wallet)
        .filter(Wallet.user_id == authenticated_user.user_id)
        .first()
    )

    if user_wallet is None:
        raise HTTPException(
            status_code=404,
            detail="Wallet not found"
        )

    return user_wallet


# --------------------------------------------------
# 2. ADD MONEY
# --------------------------------------------------

@router.post("/add-money", response_model=TransactionResponse)
def add_money(
    request: AddMoneyRequest,
    idempotency_key: str = Header(
        ...,
        alias="Idempotency-Key",
        min_length=1,
        max_length=64
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        # Step 1: Fetch and lock user's wallet
        user_wallet = (
            db.query(Wallet)
            .filter(Wallet.user_id == current_user.user_id)
            .with_for_update()
            .first()
        )

        if user_wallet is None:
            raise HTTPException(
                status_code=404,
                detail="Wallet not found"
            )

        # Step 2: Check whether idempotency key was used before
        existing_transaction = get_existing_transaction(
            db,
            current_user.user_id,
            idempotency_key
        )

        if existing_transaction is not None:

            # Check transaction type and request details
            if (
                existing_transaction.transaction_type != "ADD_MONEY"
                or existing_transaction.amount != request.amount
                or existing_transaction.source_wallet_id is not None
                or existing_transaction.destination_wallet_id != user_wallet.wallet_id
            ):
                raise HTTPException(
                    status_code=409,
                    detail="Idempotency key already used for another or different transaction"
                )

            response = prepare_transaction_response(
                existing_transaction
            )

            db.rollback()
            return response

        # Step 3: Update wallet balance
        user_wallet.balance += request.amount

        # Step 4: Create transaction record
        new_transaction = Transaction(
            source_wallet_id=None,
            destination_wallet_id=user_wallet.wallet_id,
            transaction_type="ADD_MONEY",
            initiated_by=current_user.user_id,
            idempotency_key=idempotency_key,
            amount=request.amount,
            status="SUCCESS"
        )

        db.add(new_transaction)

        # Step 5: Commit both changes atomically
        db.commit()

        db.refresh(new_transaction)

        return new_transaction

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()

        # Check whether another concurrent request used this key
        existing_transaction = get_existing_transaction(
            db,
            current_user.user_id,
            idempotency_key
        )

        if existing_transaction is not None:

            if (
                existing_transaction.transaction_type == "ADD_MONEY"
                and existing_transaction.amount == request.amount
                and existing_transaction.source_wallet_id is None
            ):
                # Verify destination wallet
                wallet_id = (
                    db.query(Wallet.wallet_id)
                    .filter(Wallet.user_id == current_user.user_id)
                    .scalar()
                )

                if existing_transaction.destination_wallet_id == wallet_id:
                    response = prepare_transaction_response(
                        existing_transaction
                    )
                    db.rollback()
                    return response

            db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Idempotency key already used for another or different transaction"
            )

        db.rollback()

        logger.exception("Database integrity error during add-money")

        raise HTTPException(
            status_code=409,
            detail="Transaction could not be created due to a database conflict"
        )

    except Exception:
        db.rollback()
        logger.exception("Unexpected error during add-money")

        raise HTTPException(
            status_code=500,
            detail="Something went wrong while processing the transaction"
        )


# --------------------------------------------------
# 3. TRANSFER MONEY
# --------------------------------------------------

@router.post("/transfer", response_model=TransactionResponse)
def transfer_money(
    request: TransferRequest,
    idempotency_key: str = Header(
        ...,
        alias="Idempotency-Key",
        min_length=1,
        max_length=64
    ),
    db: Session = Depends(get_db),
    authenticated_sender: User = Depends(get_current_user)
):

    # Step 1: Prevent self-transfer
    if authenticated_sender.user_id == request.receiver_id:
        raise HTTPException(
            status_code=400,
            detail="Cannot transfer money to your own account"
        )

    try:
        # Step 2: Find sender and receiver wallet IDs
        sender_wallet_id = (
            db.query(Wallet.wallet_id)
            .filter(
                Wallet.user_id == authenticated_sender.user_id
            )
            .scalar()
        )

        receiver_wallet_id = (
            db.query(Wallet.wallet_id)
            .filter(
                Wallet.user_id == request.receiver_id
            )
            .scalar()
        )

        if sender_wallet_id is None:
            raise HTTPException(
                status_code=404,
                detail="Sender wallet does not exist"
            )

        if receiver_wallet_id is None:
            raise HTTPException(
                status_code=404,
                detail="Receiver wallet does not exist"
            )

        # Step 3: Lock both wallets in ascending ID order
        wallet_ids = sorted([
            sender_wallet_id,
            receiver_wallet_id
        ])

        locked_wallets = (
            db.query(Wallet)
            .filter(Wallet.wallet_id.in_(wallet_ids))
            .order_by(Wallet.wallet_id.asc())
            .with_for_update()
            .all()
        )

        if len(locked_wallets) != 2:
            raise HTTPException(
                status_code=404,
                detail="One or both wallets not found"
            )

        wallets = {
            wallet.wallet_id: wallet
            for wallet in locked_wallets
        }

        sender_wallet = wallets[sender_wallet_id]
        receiver_wallet = wallets[receiver_wallet_id]

        # Step 4: Check idempotency key
        existing_transaction = get_existing_transaction(
            db,
            authenticated_sender.user_id,
            idempotency_key
        )

        if existing_transaction is not None:

            if (
                existing_transaction.transaction_type != "TRANSFER"
                or existing_transaction.source_wallet_id != sender_wallet_id
                or existing_transaction.destination_wallet_id != receiver_wallet_id
                or existing_transaction.amount != request.amount
            ):
                raise HTTPException(
                    status_code=409,
                    detail="Idempotency key already used for another or different transaction"
                )

            response = prepare_transaction_response(
                existing_transaction
            )

            db.rollback()
            return response

        # Step 5: Check sender's balance
        if sender_wallet.balance < request.amount:
            raise HTTPException(
                status_code=400,
                detail="Insufficient balance"
            )

        # Step 6: Update both wallet balances
        sender_wallet.balance -= request.amount
        receiver_wallet.balance += request.amount

        # Step 7: Create transaction record
        new_transaction = Transaction(
            source_wallet_id=sender_wallet.wallet_id,
            destination_wallet_id=receiver_wallet.wallet_id,
            transaction_type="TRANSFER",
            initiated_by=authenticated_sender.user_id,
            idempotency_key=idempotency_key,
            amount=request.amount,
            status="SUCCESS"
        )

        db.add(new_transaction)

        # Step 8: Commit both wallet updates and transaction
        db.commit()

        db.refresh(new_transaction)

        return new_transaction

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()

        # Check whether another concurrent request used this key
        existing_transaction = get_existing_transaction(
            db,
            authenticated_sender.user_id,
            idempotency_key
        )

        if existing_transaction is not None:

            if (
                existing_transaction.transaction_type == "TRANSFER"
                and existing_transaction.source_wallet_id == sender_wallet_id
                and existing_transaction.destination_wallet_id == receiver_wallet_id
                and existing_transaction.amount == request.amount
            ):
                response = prepare_transaction_response(
                    existing_transaction
                )

                db.rollback()
                return response

            db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Idempotency key already used for another or different transaction"
            )

        db.rollback()

        logger.exception("Database integrity error during transfer")

        raise HTTPException(
            status_code=409,
            detail="Transaction could not be created due to a database conflict"
        )

    except Exception:
        db.rollback()
        logger.exception("Unexpected error during transfer")

        raise HTTPException(
            status_code=500,
            detail="Something went wrong while processing the transaction"
        )
