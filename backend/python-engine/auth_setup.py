from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base
import hashlib

engine = create_engine("sqlite:///./capd_core.db")
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class DBUser(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    role = Column(String) # 'admin' or 'lecturer'

Base.metadata.create_all(bind=engine)
db = SessionLocal()

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

if not db.query(DBUser).filter_by(username="admin").first():
    db.add(DBUser(username="admin", password_hash=hash_pw("admin123"), role="admin"))
if not db.query(DBUser).filter_by(username="lecturer").first():
    db.add(DBUser(username="lecturer", password_hash=hash_pw("lecturer123"), role="lecturer"))

db.commit()
print("Auth setup complete.")
