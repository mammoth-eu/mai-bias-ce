import os

from fastapi import FastAPI, Header
from pydantic import BaseModel
from typing import Annotated
from dotenv import load_dotenv
from sqlalchemy import create_engine

app = FastAPI()


# origins = [
#     "http://localhost",
#     "http://localhost:5173",
#     "http://localhost:8080",
#     "http://api:8080",
# ]

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=origins,
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


# Models


class Component(BaseModel):
    id: str
    name: str
    description: str
    parameter_info: str | None
    parameter_default: dict | None


class ComponentSelection(BaseModel):
    id: str
    parameters_value: dict | None


class Domain(BaseModel):
    id: str
    name: str


class Selections(BaseModel):
    uuid: str | None = None
    name: str | None = None
    group: str | None = None
    attributes: list[str] | None = None
    ai_model_loader: ComponentSelection | None = None
    data_loader: ComponentSelection | None = None
    domain: str | None = None
    metrics: list[ComponentSelection] | None = None
    url_data: str | None = None
    url_model: str | None = None
    attributes: list[str] | None = None


class Data(BaseModel):
    attributes: list [str] | None = None
    loaders: list[Component] | None = None
    domains: list[Domain] | None = None
    metrics: list[Component] | None = None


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


@app.get("/check-db")
def check_db():
    load_dotenv()
    db_user: str = os.getenv("API_POSTGRES_USER")
    db_pass: str = os.getenv("API_POSTGRES_PASSWORD")
    db_name: str = os.getenv("API_POSTGRES_DATABASE")
    db_host: str = os.getenv("API_POSTGRES_HOST")
    db_port: str = os.getenv("API_POSTGRES_PORT")
    engine = create_engine(
        f"postgresql+psycopg2://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
    )
    if engine is not None:
        return {"message": "DB check ok"}
    else:
        return {"message": "DB check NOT ok"}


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


@app.get("/wizard/databias/data/{uuid}", response_model=WizardInformation)
async def read_item(uuid: str):
    domain = Domain(id="financial", name="Financial")
    data_loader = Component(id="csv", name="CSV Loader", description="CSV data loader",
                            parameter_info="None", parameter_default={})
    ai_model_loader = Component(id="onnx", name="ONNX Loader", description="ONNX model loader",
                                parameter_info="None", parameter_default={})
    metric = Component(id="simple", name="Simple Metric", description="Simple Bias metric",
                       parameter_info="None", parameter_default={})
    selected_data_loader = ComponentSelection(id="csv", parameters_value={})
    selected_model_loader = ComponentSelection(id="onnx", parameters_value={"on_bad_lines" : "skip", "delimiter" : ";"})
    selected_metric = ComponentSelection(id="simple", parameters_value={})
    selection = Selections(
        uuid=uuid,
        name="Fairness Analysis",
        group="Group A",
        attributes=["age", "sex"],
        data_loader=selected_data_loader,
        ai_model_loader=selected_model_loader,
        domain="finance",
        metrics=[selected_metric],
        url_data="http://www.sampleurl.com",
        url_model="http://www.samplemodelurl.com",
    )
    data = Data(
        attributes=["age", "sex", "race"],
        loaders=[data_loader, ai_model_loader],
        domains=[domain],
        metrics=[metric],
    )
    result = WizardInformation(
        selections=selection,
        data=data,
    )
    return result
