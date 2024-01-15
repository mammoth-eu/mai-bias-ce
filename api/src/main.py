from fastapi import FastAPI, Header
from pydantic import BaseModel
from typing import Annotated

# Please note that this file is just a working sample of some of FastApi capabilities
# For bigger apps, the suggested file structure is provided at:
# https://fastapi.tiangolo.com/tutorial/bigger-applications/
# FastAPI resources at: https://fastapi.tiangolo.com


app = FastAPI()

# origins = [
#     "http://localhost",
#     "http://localhost:8080",
#     "http://api:8080",
# ]
#
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=origins,
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


# Models


class Loader(BaseModel):
    id: str
    value: str


class Domain(BaseModel):
    id: str
    value: str


class Metric(BaseModel):
    id: str
    value: str


class Selections(BaseModel):
    uuid: str | None = None
    name: str | None = None
    group: str | None = None
    loader: str | None = None
    domain: str | None = None
    metrics: list[str] | None = None
    url_data: str | None = None
    url_model: str | None = None


class Data(BaseModel):
    loaders: list[Loader] | None = None
    domains: list[Domain] | None = None
    metrics: list[Metric] | None = None


class WizardInformation(BaseModel):
    selections: Selections | None = None
    data: Data | None = None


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
    domain = Domain(id="financial", value="Financial")
    loader = Loader(id="csv", value="CSV Loader")
    metric = Metric(id="simple", value="Simple Metric")
    selection = Selections(
        uuid=rsid,
        name="John",
        group="Group A",
        loader="csv",
        domain="finance",
        metrics=["simple"],
        url_data="http://www.sampleurl.com",
        url_model="http://www.samplemodelurl.com",
    )
    data = Data(
        loaders=[loader],
        domains=[domain],
        metrics=[metric],
    )
    result = WizardInformation(
        selections=selection,
        data=data,
    )
    return result
