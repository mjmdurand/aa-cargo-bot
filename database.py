from sqlalchemy import create_engine, Column, Integer, BigInteger, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# ============================================
# DATABASE CONFIG
# ============================================

DATABASE_URL = "mysql+mysqlconnector://user:password@localhost/archeageapp"

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# ============================================
# TABLE MODELS
# ============================================

class User(Base):
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    login = Column(String(255), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    rights = Column(String(50), nullable=False)
    mail = Column(String(255), nullable=True)

class Timer(Base):
    __tablename__ = "timers"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    timestamp = Column(BigInteger, nullable=False)
    starting_point = Column(Integer, nullable=False)
    user = Column(BigInteger, nullable=False)  # FK vers users.id
    server_description = Column(String(255), nullable=False)
    available = Column(Integer, nullable=False)

# ============================================
# HELPERS
# ============================================

def get_servers():
    """
    Return list of servers having available = 1
    """
    session = SessionLocal()
    rows = session.query(Timer.server_description).filter(Timer.available == 1).distinct().all()
    session.close()
    return [r[0] for r in rows]

def get_or_create_user(login: str) -> int:
    """
    Return the user id corresponding to login.
    Create a new user with password 'test' if not exists.
    """
    session = SessionLocal()
    user = session.query(User).filter(User.login == login).first()
    if not user:
        user = User(
            login=login,
            password="test",
            rights="user",
            mail=""
        )
        session.add(user)
        session.commit()
    user_id = user.id
    session.close()
    return user_id
