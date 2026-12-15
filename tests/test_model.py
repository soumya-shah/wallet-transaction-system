from app.database import Base
from app.models import User, Wallet, Transaction, FraudAlert

print(Base.metadata.tables.keys())

