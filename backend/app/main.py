from dotenv import load_dotenv
load_dotenv()
import os, time, secrets, copy
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select, delete, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError
from datetime import datetime, timezone, timedelta
from .db import Base,engine,Session,User,Token,Roadmap,Activity,password_hash,verify_password,token_digest
from .schemas import Intake, Account, Progress, ScheduleUpdate
from .planner import generate,view,PlanError,mode,model,profile_for

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine); yield
app=FastAPI(title='SkillPath AI',version='1.0.0',lifespan=lifespan)
origins=[x.strip() for x in os.getenv('FRONTEND_URL','http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000,http://127.0.0.1:8000').split(',') if x.strip()]
app.add_middleware(CORSMiddleware,allow_origins=origins,allow_methods=['GET','POST','PATCH','DELETE'],allow_headers=['Authorization','Content-Type'])
security=HTTPBearer(auto_error=False)
def db_session():
    with Session() as db: yield db

def current_user(auth:HTTPAuthorizationCredentials|None=Depends(security),db=Depends(db_session)):
    if not auth: raise HTTPException(401,'Sign in first.')
    tok=db.get(Token,token_digest(auth.credentials))
    if not tok or tok.expires<int(time.time()): raise HTTPException(401,'Session expired or invalid.')
    user=db.get(User,tok.user_id)
    if not user: raise HTTPException(401,'Session invalid.')
    return user

def session_token(db,user):
    token=secrets.token_urlsafe(32); db.add(Token(digest=token_digest(token),user_id=user.id,expires=int(time.time())+7*86400)); db.commit(); return {'token':token,'email':user.email}

def owned(db,user,id):
    r=db.get(Roadmap,id)
    if not r or r.user_id!=user.id: raise HTTPException(404,'Roadmap not found.')
    return r

def output(r):
    a=view(r.data)
    with Session() as db:
        today=datetime.now(timezone.utc); monday=(today-timedelta(days=today.weekday())).replace(hour=0,minute=0,second=0,microsecond=0).isoformat(timespec='seconds')
        a['weekly_minutes']=db.scalar(select(func.coalesce(func.sum(Activity.minutes),0)).where(Activity.roadmap_id==r.id,Activity.created_at>=monday)) or 0
    return {'id':r.id,'created_at':r.created_at,'revision':r.revision,**a}
def save(db):
    try: db.commit()
    except StaleDataError: db.rollback(); raise HTTPException(409,'Roadmap changed in another session. Reload and retry.')

@app.get('/api/health')
def health(): return {'status':'ok','mode':mode(),'model':model()}
@app.post('/api/auth/register',status_code=201)
def register(a:Account,db=Depends(db_session)):
    user=User(email=a.email,password=password_hash(a.password)); db.add(user)
    try: db.commit()
    except IntegrityError: db.rollback(); raise HTTPException(409,'Email already registered.')
    return session_token(db,user)
@app.post('/api/auth/login')
def login(a:Account,db=Depends(db_session)):
    user=db.scalar(select(User).where(User.email==a.email))
    if not user or not verify_password(a.password,user.password): raise HTTPException(401,'Incorrect email or password.')
    return session_token(db,user)
@app.post('/api/auth/logout')
def logout(auth:HTTPAuthorizationCredentials|None=Depends(security),db=Depends(db_session),user=Depends(current_user)):
    db.execute(delete(Token).where(Token.digest==token_digest(auth.credentials))); db.commit(); return {'ok':True}
@app.get('/api/roadmaps')
def list_roadmaps(db=Depends(db_session),user=Depends(current_user)):
    return [{'id':r.id,'target':r.target,'created_at':r.created_at,'progress':view(r.data)['progress'],'mode':r.data['mode']} for r in db.scalars(select(Roadmap).where(Roadmap.user_id==user.id).order_by(Roadmap.created_at.desc()))]
@app.post('/api/roadmaps',status_code=201)
def create(i:Intake,db=Depends(db_session),user=Depends(current_user)):
    try: data=generate(i,db)
    except PlanError as e: raise HTTPException(422,str(e))
    r=Roadmap(user_id=user.id,target=data['target'],data=data); db.add(r); db.commit(); return output(r)
@app.get('/api/roadmaps/{id}')
def get(id:str,db=Depends(db_session),user=Depends(current_user)): return output(owned(db,user,id))
@app.delete('/api/roadmaps/{id}')
def remove(id:str,db=Depends(db_session),user=Depends(current_user)):
    r=owned(db,user,id); db.execute(delete(Activity).where(Activity.roadmap_id==id)); db.delete(r); save(db); return {'ok':True}
@app.get('/api/roadmaps/{id}/activity')
def activity(id:str,db=Depends(db_session),user=Depends(current_user)):
    owned(db,user,id); return [{'id':x.id,'topic_id':x.topic_id,'minutes':x.minutes,'note':x.note,'status':x.status,'created_at':x.created_at} for x in db.scalars(select(Activity).where(Activity.roadmap_id==id).order_by(Activity.created_at.desc(),Activity.id.desc()))]
@app.patch('/api/roadmaps/{id}/topics/{topic_id}')
def progress(id:str,topic_id:str,p:Progress,db=Depends(db_session),user=Depends(current_user)):
    r=owned(db,user,id); data=copy.deepcopy(r.data); by={x['id']:x for x in data['topics']}; t=by.get(topic_id)
    if not t: raise HTTPException(404,'Topic not found.')
    if p.status is None and not p.minutes and not p.note and p.concepts_done is None: raise HTTPException(422,'No update provided.')
    if t['gap']=='known': raise HTTPException(409,'Previously known topics are excluded from tracked learning. Create a new profile to revise prior knowledge.')
    if any(by[x]['status']!='completed' for x in t['prerequisites']): raise HTTPException(409,'Complete prerequisites first.')
    if p.concepts_done is not None:
        if not set(p.concepts_done)<=set(t['concepts']) or len(set(p.concepts_done))!=len(p.concepts_done): raise HTTPException(422,'Invalid concept selection.')
        t['concepts_done']=p.concepts_done
        if t['status']=='completed' and len(t['concepts_done'])<len(t['concepts']): t['status']='in_progress'
        if t['concepts_done'] and t['status']=='not_started': t['status']='in_progress'
        if t['concepts'] and len(t['concepts_done'])==len(t['concepts']): t['status']='completed'
    if p.status is not None:
        t['status']=p.status
        if p.status=='completed': t['concepts_done']=list(t['concepts'])
        elif p.status=='not_started': t['concepts_done']=[]
        elif t['concepts'] and len(t['concepts_done'])==len(t['concepts']): t['concepts_done']=[]
    if t['status']!='completed' and any(topic_id in x['prerequisites'] and x['status'] in ('in_progress','completed') and x['gap']!='known' for x in by.values()): raise HTTPException(409,'Reopen dependent topics before reopening this prerequisite.')
    t['minutes']+=p.minutes
    if p.minutes and t['status']=='not_started': t['status']='in_progress'
    db.add(Activity(roadmap_id=id,topic_id=topic_id,minutes=p.minutes,note=p.note,status=t['status'])); r.data=data; save(db); return output(r)
@app.patch('/api/roadmaps/{id}/availability')
def schedule(id:str,p:ScheduleUpdate,db=Depends(db_session),user=Depends(current_user)):
    r=owned(db,user,id); data=copy.deepcopy(r.data)
    try: profile=profile_for(Intake(target=data['target'],current_skills='',experience=data['experience'],availability=p.availability,preference=data['preference']))
    except PlanError as e: raise HTTPException(422,str(e))
    data['profile']['weekly_hours']=profile.weekly_hours; data['profile']['uncertainty']=profile.uncertainty; data['availability']=p.availability; r.data=data; save(db); return output(r)

# Optional same-origin offline UI for environments without npm access.
if os.getenv('SERVE_OFFLINE_UI','0')=='1':
    from pathlib import Path
    from fastapi.responses import RedirectResponse
    from fastapi.staticfiles import StaticFiles
    root=Path(__file__).resolve().parents[2]/'frontend'
    @app.get('/',include_in_schema=False)
    def offline_home(): return RedirectResponse('/offline.html')
    app.mount('/',StaticFiles(directory=root,html=True),name='offline-ui')
