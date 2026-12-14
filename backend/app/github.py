import os
import requests
from fastapi import HTTPException
BASE="https://api.github.com"
def headers():
    token=os.getenv("GITHUB_TOKEN","").strip()
    if not token:
        raise HTTPException(503,"GitHub is not configured. Set GITHUB_TOKEN on the server.")
    return {"Accept":"application/vnd.github+json","Authorization":f"Bearer {token}","X-GitHub-Api-Version":"2022-11-28"}
def call(method,path,**kwargs):
    try:
        r=requests.request(method,BASE+path,headers=headers(),timeout=20,**kwargs)
    except requests.RequestException:
        raise HTTPException(502,"GitHub API is unreachable")
    if r.status_code==401:
        raise HTTPException(502,"GitHub token is invalid or expired")
    if r.status_code==403:
        raise HTTPException(502,"GitHub denied access; check PAT permissions and rate limits")
    if r.status_code==404:
        raise HTTPException(404,"GitHub resource not found or inaccessible")
    if not r.ok and r.status_code!=204:
        raise HTTPException(502,f"GitHub API error {r.status_code}")
    return r.json() if r.content else {}
