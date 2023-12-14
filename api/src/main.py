from fastapi import FastAPI, Header
from pydantic import BaseModel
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
async def health_check():
    return {"status": "ok"}


@app.get("/keycloak-protected")
async def protected(
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    return {
        "message": "Hello World",
        "authorization": Authorization,
        "id": x_user_id,
        "name": x_user_name,
        "email": x_user_email,
    }


@app.get("/wizard/databias/data/{rsid}", response_model=WizardInformation)
async def read_item(rsid: str):
    domain = Domain(id=1, value="Financial")
    loader = Loader(id=1, value="CSV Loader")
    result = WizardInformation(
        uuid=rsid,
        name="John",
        group="Group A",
        loader=loader,
        domain=domain,
        path="http://www.sampleurl.com",
    )
    return result
