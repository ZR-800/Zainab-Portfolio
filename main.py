from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Text, Boolean, select
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from dotenv import load_dotenv
import os

BASE = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE, '.env'))
DB_URL = os.getenv('DATABASE_URL', 'sqlite:///' + os.path.join(BASE, 'portfolio.db'))
connect_args = {'check_same_thread': False} if DB_URL.startswith('sqlite') else {}
engine = create_engine(DB_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

class Project(Base):
    __tablename__ = 'projects'
    id = Column(Integer, primary_key=True)
    title = Column(String(120), nullable=False)
    category = Column(String(100), default='Development')
    description = Column(Text, default='')
    stack = Column(String(300), default='')
    live_url = Column(String(500), default='')
    repo_url = Column(String(500), default='')
    featured = Column(Boolean, default=True)

Base.metadata.create_all(engine)
app = FastAPI(title='Zainab Rizwan | Portfolio')
app.add_middleware(SessionMiddleware, secret_key=os.getenv('SESSION_SECRET', 'change-this-session-secret-before-deploying'))
app.mount('/static', StaticFiles(directory=os.path.join(BASE, 'static')), name='static')
templates = Jinja2Templates(directory=os.path.join(BASE, 'templates'))

def get_db():
    db=SessionLocal()
    try: yield db
    finally: db.close()

def seed():
    db=SessionLocal()
    if not db.query(Project).count():
        db.add_all([
            Project(title='Hospital Management System', category='Full-stack Web Application', description='A responsive hospital operations platform that brings patient, doctor, department, appointment, admission, treatment, medicine, prescription, medical-record and billing workflows into one system.', stack='Python · FastAPI · PostgreSQL · Neon · SQLAlchemy · HTML · CSS · JavaScript', live_url='https://hms-wlv0.onrender.com', repo_url='https://github.com/ZR-800/HMS', featured=True),
            Project(title='WattWise – Smart Electricity Bill Estimator', category='Real Analysis Project', description='An interactive electricity bill estimator with configurable progressive tariff slabs, provider settings, taxes, adjustments, meter readings, local bill history and export tools. Its mathematical lab explores piecewise tariff functions, continuity, limits, graphs and marginal rates.', stack='HTML · CSS · JavaScript · LocalStorage · Piecewise Functions', live_url='/static/projects/wattwise.html', repo_url='', featured=True)
        ])
        db.commit()
    db.close()
seed()

@app.get('/', response_class=HTMLResponse)
def home(request: Request, db: Session=Depends(get_db)):
    projects=db.query(Project).order_by(Project.id).all()
    return templates.TemplateResponse(request=request, name='index.html', context={'request': request, 'projects': projects})

@app.get('/admin', response_class=HTMLResponse)
def admin(request: Request, db: Session=Depends(get_db)):
    if not request.session.get('admin'): return RedirectResponse('/admin/login', status_code=303)
    return templates.TemplateResponse(request=request, name='admin.html', context={'request': request, 'projects': db.query(Project).order_by(Project.id).all()})

@app.get('/admin/login', response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name='login.html', context={'request': request, 'error': ''})

@app.post('/admin/login', response_class=HTMLResponse)
def login(request: Request, username: str=Form(...), password: str=Form(...)):
    expected_user=os.getenv('ADMIN_USERNAME','admin')
    expected_pass=os.getenv('ADMIN_PASSWORD')
    if not expected_pass:
        return templates.TemplateResponse(request=request, name='login.html', context={'request': request, 'error': 'Set ADMIN_PASSWORD in your .env file before signing in.'}, status_code=503)
    if username != expected_user or password != expected_pass:
        return templates.TemplateResponse(request=request, name='login.html', context={'request': request, 'error': 'Incorrect username or password.'}, status_code=401)
    request.session['admin']=True
    return RedirectResponse('/admin', status_code=303)

@app.post('/admin/logout')
def logout(request: Request):
    request.session.clear(); return RedirectResponse('/', status_code=303)

def require_admin(request: Request):
    if not request.session.get('admin'): raise HTTPException(status_code=401, detail='Please sign in.')

@app.post('/admin/projects')
def add_project(request: Request, title: str=Form(...), category: str=Form('Development'), description: str=Form(''), stack: str=Form(''), live_url: str=Form(''), repo_url: str=Form(''), db: Session=Depends(get_db)):
    require_admin(request)
    db.add(Project(title=title,category=category,description=description,stack=stack,live_url=live_url,repo_url=repo_url)); db.commit()
    return RedirectResponse('/admin',status_code=303)

@app.post('/admin/projects/{project_id}/delete')
def delete_project(project_id:int, request:Request, db:Session=Depends(get_db)):
    require_admin(request); item=db.get(Project,project_id)
    if item: db.delete(item); db.commit()
    return RedirectResponse('/admin',status_code=303)

@app.post('/admin/projects/{project_id}/update')
def update_project(project_id:int, request:Request, title:str=Form(...), category:str=Form(''), description:str=Form(''), stack:str=Form(''), live_url:str=Form(''), repo_url:str=Form(''), db:Session=Depends(get_db)):
    require_admin(request); item=db.get(Project,project_id)
    if item:
        item.title=title; item.category=category; item.description=description; item.stack=stack; item.live_url=live_url; item.repo_url=repo_url; db.commit()
    return RedirectResponse('/admin',status_code=303)
