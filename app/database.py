
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker,DeclarativeBase

from app.config import(
    DB_HOST ,            
    DB_PORT,
    DB_USER,
    DB_PASSWORD,
    DB_NAME
)


# creating database url
database_url=URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME

)

# create engine
engine=create_engine(database_url,echo=True)

# create session
sessionlocal=sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

# creating declarative base
class Base(DeclarativeBase):
    pass


def get_db():
    db=sessionlocal()
    try:
        yield db
    finally:
        db.close()
