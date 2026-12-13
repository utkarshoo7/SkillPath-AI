import os,tempfile
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
_tmp=tempfile.TemporaryDirectory()
os.environ['DATABASE_URL']='sqlite:///'+str(Path(_tmp.name)/'tests.db')
os.environ['AI_MODE']='demo'
os.environ['SERVE_OFFLINE_UI']='0'
from app.main import app
from app.db import Base,engine
@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    with TestClient(app) as c: yield c
@pytest.fixture
def auth(client):
    r=client.post('/api/auth/register',json={'email':'learner@example.com','password':'test-password-123'}); assert r.status_code==201
    return {'Authorization':'Bearer '+r.json()['token']}
@pytest.fixture
def payload(): return {'target':'Machine Learning','current_skills':'Python, basic Statistics','experience':'beginner','availability':'2 hours on weekdays and 5 hours on Sunday','preference':'reading'}
@pytest.fixture
def roadmap(client,auth,payload):
    r=client.post('/api/roadmaps',json=payload,headers=auth); assert r.status_code==201,r.text
    return r.json()
