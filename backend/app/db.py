import os, secrets, hashlib, hmac
from datetime import datetime, timezone
from sqlalchemy import create_engine, String, Text, Integer, ForeignKey, UniqueConstraint, JSON
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def uid(): return secrets.token_hex(16)
url=os.getenv('DATABASE_URL','sqlite:///./skillpath.db')
if url.startswith('postgres://'): url=url.replace('postgres://','postgresql+psycopg://',1)
if url.startswith('postgresql://'): url=url.replace('postgresql://','postgresql+psycopg://',1)
engine=create_engine(url,connect_args={'check_same_thread':False} if url.startswith('sqlite') else {},pool_pre_ping=True)
Session=sessionmaker(bind=engine,expire_on_commit=False)
class Base(DeclarativeBase): pass
class User(Base):
    __tablename__='users'
    id: Mapped[str]=mapped_column(String(32),primary_key=True,default=uid)
    email: Mapped[str]=mapped_column(String(254),unique=True)
    password: Mapped[str]=mapped_column(String(256))
class Token(Base):
    __tablename__='tokens'
    digest: Mapped[str]=mapped_column(String(64),primary_key=True)
    user_id: Mapped[str]=mapped_column(ForeignKey('users.id'),index=True)
    expires: Mapped[int]=mapped_column(Integer)
class GraphCache(Base):
    __tablename__='graph_cache'
    key: Mapped[str]=mapped_column(String(64),primary_key=True)
    target: Mapped[str]=mapped_column(String(180))
    model: Mapped[str]=mapped_column(String(120))
    data: Mapped[dict]=mapped_column(JSON)
    created_at: Mapped[str]=mapped_column(String(40),default=now)
class Roadmap(Base):
    __tablename__='roadmaps'
    id: Mapped[str]=mapped_column(String(32),primary_key=True,default=uid)
    user_id: Mapped[str]=mapped_column(ForeignKey('users.id'),index=True)
    target: Mapped[str]=mapped_column(String(180))
    data: Mapped[dict]=mapped_column(JSON)
    created_at: Mapped[str]=mapped_column(String(40),default=now)
    revision: Mapped[int]=mapped_column(Integer,default=1)
    __mapper_args__={'version_id_col':revision}
class Activity(Base):
    __tablename__='activities'
    id: Mapped[str]=mapped_column(String(32),primary_key=True,default=uid)
    roadmap_id: Mapped[str]=mapped_column(ForeignKey('roadmaps.id'),index=True)
    topic_id: Mapped[str]=mapped_column(String(64))
    minutes: Mapped[int]=mapped_column(Integer,default=0)
    note: Mapped[str]=mapped_column(Text,default='')
    status: Mapped[str]=mapped_column(String(20))
    created_at: Mapped[str]=mapped_column(String(40),default=now)
def password_hash(password):
    salt=secrets.token_hex(16)
    return salt+':'+hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=16384,r=8,p=1).hex()
def verify_password(password,stored):
    salt,digest=stored.split(':'); actual=hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=16384,r=8,p=1).hex()
    return hmac.compare_digest(actual,digest)
def token_digest(token): return hashlib.sha256(token.encode()).hexdigest()
