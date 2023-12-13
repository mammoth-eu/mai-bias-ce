from fastapi import FastAPI, Query, Path, Body, Header, status, Form, Depends
from enum import Enum
from pydantic import BaseModel, HttpUrl
from typing import Annotated
from fastapi.middleware.cors import CORSMiddleware

# Please note that this file is just a working sample of some of FastApi capabilities
# For bigger apps, the suggested file structure is provided at:
# https://fastapi.tiangolo.com/tutorial/bigger-applications/
# FastAPI resources at: https://fastapi.tiangolo.com


app = FastAPI()

origins = [
    "http://localhost",
    "http://localhost:8080",
    "http://api:8080",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Models

class Loader(BaseModel):
    id: int
    value: str

class Domain(BaseModel):
    id: int
    value: str

class WizardInformation(BaseModel):
    uuid: str
    name: str | None = None
    group: str | None = None
    loader: Loader | None = None
    domain: Domain | None = None
    path: str | None = None

# Routes


@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/__health")
async def root():
    return {"status": "ok"}
    
@app.get("/keycloak-protected")
async def protected(Authorization: Annotated[str, Header()], x_user_id: Annotated[str, Header()],
                    x_user_name: Annotated[str, Header()], x_user_email: Annotated[str, Header()]):
    return {"message": "Hello World", "authorization" : Authorization,
            "id": x_user_id, "name": x_user_name, "email": x_user_email}


@app.get("/wizard/databias/data/{run_session_id}")
async def read_item(run_session_id: str) -> WizardInformation:
    sample_data = {
        "uuid": run_session_id,
        "name": "John",
        "group": "Group A",
        "loader": {"id" : "1", "name" : "CSV Loader"},
        "domain": {"id" : "1", "name" : "Financial"},
        "path": "http://www.sampleurl.com"
    }
    return sample_data