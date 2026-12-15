
from fastapi import FastAPI
from fastapi import Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database import get_db
from app.routes.auth import router as auth_router
from app.routes.wallet import router as wallet_router
from app.routes.transaction import router as transaction_router


app = FastAPI()

app.include_router(auth_router)
app.include_router(wallet_router)
app.include_router(transaction_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/db-test")
def db_test(db:Session=Depends(get_db)):
    result=db.execute(text("select 1"))
    value=result.scalar()

    return{"database":"connected","result":value}