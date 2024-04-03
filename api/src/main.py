import json
import os
from datetime import datetime

from fastapi import FastAPI, Header, HTTPException

from typing import Annotated
from dotenv import load_dotenv
from sqlalchemy import create_engine
from .dbops import ConfigDbHandler
from .yaml_handler import import_components
from .yaml_attributes_handler import import_attributes

from src.models import (
    WizardInformation,
    Domain,
    Component,
    ComponentType,
    ComponentSelection,
    Selections,
    Data,
    RunType,
    RunResponses,
)

app = FastAPI()

connection_status = db_handler = ConfigDbHandler()
if connection_status:
    db_handler.connect_to_db()
    db_handler.create_tables()
    import_components()
    import_attributes()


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


@app.get(
    "/wizard/databias/data_demo/{uuid}",
    response_model=WizardInformation,
    response_model_exclude_none=True,
)
async def read_item(uuid: str):
    domain = Domain(id="financial", name="Financial")
    loader_data = Component(
        id="csv",
        name="CSV Loader",
        description="CSV data loader",
        parameter_info="None",
        parameter_default={},
        component_type=ComponentType.LOADER_DATA,
        input_types=[],
        output_types=["csv"],
    )
    loader_model = Component(
        id="onnx",
        name="ONNX Loader",
        description="ONNX model loader",
        parameter_info="None",
        parameter_default={},
        component_type=ComponentType.LOADER_MODEL,
        input_types=[],
        output_types=["onnx"],
    )
    metric = Component(
        id="simple",
        name="Simple Metric",
        description="Simple Bias metric",
        parameter_info="None",
        parameter_default={},
        component_type=ComponentType.METRIC,
        input_types=["onnx", "csv"],
        output_types=[],
    )
    selected_data_loader = ComponentSelection(
        id="csv", parameters_value={"on_bad_lines": "skip", "delimiter": ";"}
    )
    selected_model_loader = ComponentSelection(id="onnx", parameters_value={})
    selected_metric = ComponentSelection(id="simple", parameters_value={})
    selection = Selections(
        uuid=uuid,
        name="Fairness Analysis",
        group="Group A",
        status="Initial",
        run_id="15a1c90b-6ae0-4fbf-a0d9-ae2b0499a053",
        run_type=RunType.MODEL_BIAS,
        run_start_time=datetime.now(),
        run_end_time=datetime.now(),
        attributes=["age", "sex"],
        loader_data=selected_data_loader,
        loader_model=selected_model_loader,
        domain="finance",
        metrics=[selected_metric],
        url_data="http://www.sampleurl.com",
        url_model="http://www.samplemodelurl.com",
    )
    data = Data(
        attributes=["age", "sex", "race"],
        loaders=[loader_data, loader_model],
        domains=[domain],
        metrics=[metric],
    )
    result = WizardInformation(
        selections=selection,
        data=data,
    )
    return result


@app.get("/wizard/databias/model_demo/{uuid}", response_model=WizardInformation)
async def get_model_demo(uuid: str):
    domain = Domain(id="images", name="Images")
    loader_data = Component(
        id="jpg",
        name="CSV Loader",
        description="CSV data loader",
        parameter_info="None",
        parameter_default={},
        component_type=ComponentType.LOADER_DATA,
        input_types=[],
        output_types=["csv"],
    )
    loader_model = Component(
        id="img",
        name="ONNX Loader",
        description="ONNX model loader",
        parameter_info="None",
        parameter_default={},
        component_type=ComponentType.LOADER_MODEL,
        input_types=[],
        output_types=["onnx"],
    )
    metric = Component(
        id="simpleimage",
        name="Simple Metric",
        description="Simple Bias metric",
        parameter_info="None",
        parameter_default={},
        component_type=ComponentType.METRIC,
        input_types=["onnx", "csv"],
        output_types=[],
    )
    selected_data_loader = ComponentSelection(
        id="image", parameters_value={"on_bad_lines": "skip", "delimiter": ";"}
    )
    selected_model_loader = ComponentSelection(id="imageModel", parameters_value={})
    selected_metric = ComponentSelection(id="simple_image", parameters_value={})
    selection = Selections(
        uuid=uuid,
        name="Image Analysis",
        group="Group A",
        attributes=["age", "sex"],
        loader_data=selected_data_loader,
        loader_model=selected_model_loader,
        domain="Images",
        metrics=[selected_metric],
        url_data="http://www.sampleurl.com",
        url_model="http://www.samplemodelurl.com",
    )
    data = Data(
        attributes=["shape", "owner"],
        loaders=[loader_data, loader_model],
        domains=[domain],
        metrics=[metric],
    )
    result = WizardInformation(
        selections=selection,
        data=data,
    )
    return result


@app.post("/wizard/store/{uuid}")
def store_user_selections(
    uuid: str,
    selections: Selections,
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    # def store_user_selections(uuid: str, selections: Selections,
    #                           ):
    # return ApiResult(result_message="ok")
    if uuid != selections.uuid:
        raise HTTPException(status_code=400, detail="Mismatching path and body uuid")
    # db_handler.add_wizard_selections(selections, "bobmastoras", "Bob", "bob@mastoras.com")
    db_handler.add_wizard_selections(selections, x_user_name, x_user_id, x_user_email)
    return selections


# @app.post("/wizard/storesec/{uuid}")
# def store_user_selections_sec(
#         selections: Selections,
#         Authorization: Annotated[str, Header()],
#         x_user_id: Annotated[str, Header()],
#         x_user_name: Annotated[str, Header()],
#         x_user_email: Annotated[str, Header()],
# ):
# def store_user_selections_sec(
#         selections: Selections,
# ):
#     # return ApiResult(result_message="ok")
#     return selections


@app.get(
    "/wizard/databias/model/{uuid}",
    response_model=WizardInformation,
    response_model_exclude_none=True,
)
def get_model_components(
    uuid: str,
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    # def get_model_components(uuid: str,
    #                          ):
    selection = db_handler.get_api_selections(uuid)
    data = Data(loaders=db_handler.get_api_model_components())
    result = WizardInformation(
        selections=selection,
        data=data,
    )
    return result


@app.get(
    "/wizard/databias/data/{uuid}",
    response_model=WizardInformation,
    response_model_exclude_none=True,
)
def get_data_components(
    uuid: str,
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    # def get_data_components(uuid: str,
    #                         ):
    selection = db_handler.get_api_selections(uuid)
    result_json = json.loads(selection.model_dump_json())
    print(f"RESULT_JSON: {result_json}")
    if result_json["loader_model"] is None:
        data = Data(domains=db_handler.get_api_domains())
    else:
        data = Data(
            loaders=db_handler.get_api_data_components_with(
                result_json["loader_model"]["id"]
            ),
            domains=db_handler.get_api_domains(),
        )
    result = WizardInformation(
        selections=selection,
        data=data,
    )
    return result


@app.get(
    "/wizard/databias/metric/{uuid}",
    response_model=WizardInformation,
    response_model_exclude_none=True,
)
def get_metric_components(
    uuid: str,
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    # def get_metric_components(uuid: str,
    #                           ):
    selection = db_handler.get_api_selections(uuid)
    result_json = json.loads(selection.model_dump_json())
    print(result_json)
    if result_json["loader_model"] is None or result_json["loader_data"] is None:
        data = Data()
    else:
        data = Data(
            metrics=db_handler.get_api_metric_components_with(
                result_json["loader_data"]["id"], result_json["loader_model"]["id"]
            )
        )
    result = WizardInformation(
        selections=selection,
        data=data,
    )
    return result


@app.get(
    "/wizard/databias/attributes/{uuid}",
    response_model=WizardInformation,
    response_model_exclude_none=True,
)
def get_attributes(
    uuid: str,
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    # def get_attributes(uuid: str,
    #                    ):
    selection = db_handler.get_api_selections(uuid)
    result_json = json.loads(selection.model_dump_json())
    print(result_json)
    data = Data(
        attributes=db_handler.get_api_attributes_for_domain(result_json["domain"])
    )
    result = WizardInformation(
        selections=selection,
        data=data,
    )
    return result


@app.get(
    "/wizard/databias/overview/{uuid}",
    response_model=WizardInformation,
    response_model_exclude_none=True,
)
def get_overview(
    uuid: str,
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    # def get_attributes(uuid: str,
    #                    ):
    selection = db_handler.get_api_selections(uuid)
    result = WizardInformation(
        selections=selection,
    )
    return result


@app.get(
    "/wizard/databias/submit/{uuid}",
    response_model=WizardInformation,
    response_model_exclude_none=True,
)
def submit_selections(
    uuid: str,
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    # def submit_selections(uuid: str,
    #                        ):
    selection = db_handler.submit_selections(uuid)
    result = WizardInformation(
        selections=selection,
    )
    return result


@app.get(
    "/wizard/databias/results/{uuid}",
    response_model=WizardInformation,
    response_model_exclude_none=True,
)
def get_results(
    uuid: str,
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    # def get_results(uuid: str,
    #                       ):
    selection = db_handler.get_run_artifacts(uuid)
    result = WizardInformation(
        selections=selection,
    )
    return result


@app.get(
    "/wizard/databias/runs",
    response_model=RunResponses,
    response_model_exclude_none=True,
)
def get_runs(
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    # def get_runs():
    run_responses = db_handler.get_runs_for_user(x_user_id)
    return run_responses
