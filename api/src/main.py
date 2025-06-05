import json

from fastapi import FastAPI, Header, HTTPException, Response

from typing import Annotated
from sqlalchemy import create_engine


from .config.config import (
    API_POSTGRES_USER,
    API_POSTGRES_PASSWORD,
    API_POSTGRES_DATABASE,
    API_POSTGRES_HOST,
    API_POSTGRES_PORT,
)
from .dbops import ConfigDbHandler
from .keycloak_handler import create_user, delete_kc_user, get_kc_users, handle_default_user
from .models import ComponentUrls, UserInfo, UserList
from .yaml_handler import import_components, import_components_from_url
from .yaml_attributes_handler import import_attributes

from src.models import (
    WizardInformation,
    Selections,
    Data,
    RunResponses,
    ApiResult,
)

from src.attributes_handler import sensitive_attributes_suggestions

app = FastAPI(
    title="MAMMOTh toolkit configuration engine API",
    description="""
                Mammoth toolkit configuration engine API. This module
                of Mammoth toolkit is the central module that connects
                everything else together.
                """,
    summary="Mammoth toolkit configuration engine API",
    version="0.0.1",
)

connection_status = db_handler = ConfigDbHandler()
if connection_status:
    db_handler.connect_to_db()
    db_handler.create_tables()
    import_components()
    import_attributes()
kc_status = handle_default_user()
if kc_status:
    print("Default user created")
else:
    print("Error creating default user")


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


# Routes


@app.get("/")
async def root():
    return {"message": "OK"}
    # status = handle_default_user()
    # if status:
    #     return {"message": "OK"}
    # else:
    #     return {"message": "Error creating default user"}


@app.get("/__health")
async def health_check():
    return {"status": "ok"}


@app.get("/check-db")
def check_db():
    db_user: str = API_POSTGRES_USER
    db_pass: str = API_POSTGRES_PASSWORD
    db_name: str = API_POSTGRES_DATABASE
    db_host: str = API_POSTGRES_HOST
    db_port: str = API_POSTGRES_PORT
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


@app.post(
    "/wizard/store/{uuid}",
    response_model=Selections,
    response_model_exclude_none=True,
)
def store_user_selections(
    uuid: str,
    selections: Selections,
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    if uuid != selections.uuid:
        raise HTTPException(status_code=400, detail="Mismatching path and body uuid")
    db_handler.add_wizard_selections(selections, x_user_name, x_user_id, x_user_email)
    return selections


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
    selection = db_handler.get_api_selections(uuid)
    result_json = json.loads(selection.model_dump_json())
    print(result_json)
    found_attributes = sensitive_attributes_suggestions(
        csv_url=selection.loader_data.parameters_value['path'],
        domain_attributes=db_handler.get_api_attributes_for_domain(result_json["domain"]))
    data = Data(
        attributes=found_attributes["all"],
        matching_attributes=found_attributes["suggestions"],
        )
    result = WizardInformation(
        selections=selection,
        data=data,
    )
    print(f"RESULT (Attributes): {result}")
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
async def submit_selections(
    uuid: str,
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    execution_result = db_handler.submit_selections(uuid)
    if execution_result.is_error:
        raise HTTPException(
            status_code=502,
            detail=execution_result.result_message,
        )
    return execution_result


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
    selection = db_handler.get_run_artifacts(uuid)
    result = WizardInformation(
        selections=selection,
    )
    return result


@app.get(
    "/wizard/databias/resultlinks/{uuid}",
    response_model=WizardInformation,
    response_model_exclude_none=True,
)
def get_result_links(
    uuid: str,
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    selection = db_handler.get_run_artifacts_and_logs(uuid)
    result = WizardInformation(
        selections=selection,
    )
    return result


@app.get(
    "/wizard/databias/status/{uuid}"
)
def get_run_status(
    uuid: str,
):
    status_result = db_handler.get_run_progress_status(uuid)
    #print(f"STATUS_RESULT: {status_result.data}")
    #return Response(content=status_result.data, media_type="text/html")
    return Response(content=status_result.data, media_type="text/html")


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
    run_responses = db_handler.get_runs_for_user(x_user_id)
    return run_responses


@app.post(
    "/wizard/import/component",
    response_model=ApiResult,
    response_model_exclude_none=True,
)
def import_components(
    urls: ComponentUrls,
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    api_result = import_components_from_url(urls.yaml_file_url, urls.meta_yaml_file_url)
    if api_result.is_error:
        raise HTTPException(
            status_code=502,
            detail=api_result.result_message,
        )
    return api_result


@app.post(
    "/wizard/users/add",
    response_model=ApiResult,
    response_model_exclude_none=True,
)
def add_user(
    user_info: UserInfo,
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    api_result = create_user(user_info)
    if api_result.is_error:
        raise HTTPException(
            status_code=502,
            detail=api_result.result_message,
        )
    return api_result


@app.get(
    "/wizard/users/get",
    response_model=UserList,
    response_model_exclude_none=True,
)
def get_users(
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    users = get_kc_users()
    if users.is_error:
        raise HTTPException(
            status_code=502,
            detail=users.result_message,
        )
    return users


@app.get(
    "/wizard/users/delete/{user_id}",
    response_model=ApiResult,
    response_model_exclude_none=True,
)
def delete_user(
    user_id: str,
    Authorization: Annotated[str, Header()],
    x_user_id: Annotated[str, Header()],
    x_user_name: Annotated[str, Header()],
    x_user_email: Annotated[str, Header()],
):
    api_result = delete_kc_user(user_id)
    if api_result.is_error:
        raise HTTPException(
            status_code=api_result.status_code,
            detail=api_result.result_message,
        )
    return api_result
