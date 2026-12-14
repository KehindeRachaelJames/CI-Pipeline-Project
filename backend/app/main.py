import os
from contextlib import asynccontextmanager
from fastapi import FastAPI,Depends,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel,Field
from sqlalchemy.orm import Session
from .db import Base,engine,get_db,Session as DBSession
from .models import User,Audit
from .auth import hash_password,verify_password,token_for,current_user
from .github import call
@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(bind=engine)
    db=DBSession()
    try:
        email=os.getenv("BOOTSTRAP_ADMIN_EMAIL","admin@example.com").lower()
        password=os.getenv("BOOTSTRAP_ADMIN_PASSWORD","")
        if password and not db.query(User).filter_by(email=email).first():
            db.add(User(email=email,password_hash=hash_password(password)))
            db.commit()
    finally:
        db.close()
    yield
app=FastAPI(title="PipelineHub API",version="1.0.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=os.getenv("CORS_ORIGINS","http://localhost:8080").split(","),allow_methods=["*"],allow_headers=["*"])
class Dispatch(BaseModel):
    workflow_id:str=Field(min_length=1,max_length=120)
    ref:str=Field(default="main",min_length=1,max_length=255)
    inputs:dict[str,str]={}
def record(db,user,action,detail=""):
    db.add(Audit(user_id=user.id,action=action,detail=detail[:1500]))
    db.commit()
@app.get("/api/health")
def health(): return {"status":"ok","service":"pipelinehub-api"}
@app.post("/api/auth/login")
def login(form:OAuth2PasswordRequestForm=Depends(),db:Session=Depends(get_db)):
    u=db.query(User).filter_by(email=form.username.lower()).first()
    if not u or not verify_password(form.password,u.password_hash):
        raise HTTPException(401,"Incorrect email or password")
    return {"access_token":token_for(u.email),"token_type":"bearer"}
@app.get("/api/auth/me")
def me(u:User=Depends(current_user)): return {"id":u.id,"email":u.email}
@app.get("/api/github/status")
def gh_status(u:User=Depends(current_user)): return {"configured":bool(os.getenv("GITHUB_TOKEN","").strip()),"default_owner":os.getenv("GITHUB_OWNER","")}
@app.get("/api/github/repos")
def repos(u:User=Depends(current_user),db:Session=Depends(get_db)):
    data=call("GET","/user/repos",params={"sort":"updated","per_page":100,"affiliation":"owner,collaborator,organization_member"})
    record(db,u,"github.repos.list",f"count={len(data)}")
    return [{"id":x["id"],"name":x["name"],"full_name":x["full_name"],"private":x["private"],"default_branch":x.get("default_branch","main"),"html_url":x["html_url"],"updated_at":x.get("updated_at"),"description":x.get("description")} for x in data]
@app.get("/api/github/repos/{owner}/{repo}/runs")
def runs(owner:str,repo:str,u:User=Depends(current_user),db:Session=Depends(get_db)):
    data=call("GET",f"/repos/{owner}/{repo}/actions/runs",params={"per_page":30})
    record(db,u,"github.workflow_runs.list",f"{owner}/{repo}")
    return {"total_count":data.get("total_count",0),"workflow_runs":[{"id":r["id"],"name":r.get("name"),"display_title":r.get("display_title"),"status":r.get("status"),"conclusion":r.get("conclusion"),"branch":r.get("head_branch"),"event":r.get("event"),"html_url":r.get("html_url"),"created_at":r.get("created_at"),"run_number":r.get("run_number")} for r in data.get("workflow_runs",[])]}
@app.post("/api/github/repos/{owner}/{repo}/dispatch")
def dispatch(owner:str,repo:str,b:Dispatch,u:User=Depends(current_user),db:Session=Depends(get_db)):
    call("POST",f"/repos/{owner}/{repo}/actions/workflows/{b.workflow_id}/dispatches",json={"ref":b.ref,"inputs":b.inputs})
    record(db,u,"github.workflow.dispatch",f"{owner}/{repo} workflow={b.workflow_id} ref={b.ref}")
    return {"queued":True}
@app.get("/api/audit")
def audit(u:User=Depends(current_user),db:Session=Depends(get_db)):
    rows=db.query(Audit).filter_by(user_id=u.id).order_by(Audit.created_at.desc()).limit(50).all()
    return [{"id":x.id,"action":x.action,"detail":x.detail,"created_at":x.created_at.isoformat() if x.created_at else None} for x in rows]
