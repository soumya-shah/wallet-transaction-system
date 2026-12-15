from fastapi import APIRouter, Depends,Query,HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import get_db
from app.core.security import get_current_user
from typing import Optional
from datetime import date,timedelta

from app.models.user import User
from app.models.wallet import Wallet
from app.models.transaction import Transaction

from app.schemas.transaction import TransactionResponse

router=APIRouter(
    prefix="/transactions",
    tags=["transactions"]
)

@router.get("/history",response_model=list[TransactionResponse])
def history_transactions(logged_in_user:User=Depends(get_current_user),db:Session=Depends(get_db),skip: int= Query(0, ge=0),limit: int=Query(10 ,ge=1 ,le=100),transaction_type:Optional[str]=None,transaction_status:Optional[str]=None,start_date:Optional[date]=None,end_date:Optional[date]=None):
    logged_in_wallet_id=db.query(Wallet.wallet_id).filter(Wallet.user_id==logged_in_user.user_id).scalar()
    if logged_in_wallet_id is None:
        raise HTTPException(
            status_code=404,
            detail="wallet not found"
        )
    transactions_query=db.query(Transaction).filter(
        or_(
            Transaction.initiated_by==logged_in_user.user_id ,
            Transaction.source_wallet_id==logged_in_wallet_id,
            Transaction.destination_wallet_id==logged_in_wallet_id
        )
        
    )

    if transaction_type is not None:
        transactions_query=transactions_query.filter(Transaction.transaction_type==transaction_type)
    if transaction_status is not None:
        transactions_query=transactions_query.filter(Transaction.status==transaction_status)
    if start_date is not None:
        transactions_query=transactions_query.filter(Transaction.created_at>=start_date)
    if end_date is not None:
        next_day=end_date+timedelta(days=1)
        transactions_query=transactions_query.filter(Transaction.created_at<next_day)
        
    transactions_query=transactions_query.order_by(Transaction.created_at.desc()).offset(skip).limit(limit).all()
   

    return transactions_query


@router.get("/{transaction_id}",response_model=TransactionResponse)
def transaction_id(transaction_id:int,logged_in_user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    logged_in_wallet_id=db.query(Wallet.wallet_id).filter(Wallet.user_id==logged_in_user.user_id).scalar()
    transaction_query=db.query(Transaction).filter(Transaction.transaction_id==transaction_id).first()
    if transaction_query is None:
        raise HTTPException(
            status_code=404,
            detail="no transaction found"
        )
    if (
            
        transaction_query.initiated_by!=logged_in_user.user_id and
        transaction_query.source_wallet_id!=logged_in_wallet_id and 
        transaction_query.destination_wallet_id!=logged_in_wallet_id
        
    ):
        raise HTTPException(
            status_code=404,
            detail="transaction not found"
        )

    return transaction_query

        
