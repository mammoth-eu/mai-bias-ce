from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel


class ComponentType(StrEnum):
    LOADER_DATA = "LOADER_DATA"
    LOADER_MODEL = "LOADER_MODEL"
    METRIC = "METRIC"


class RunType(StrEnum):
    MODEL_BIAS = "MODEL_BIAS"
    DATA_BIAS = "DATA_BIAS"


class ResultIds(StrEnum):
    STATUS_OK = "STATUS_OK"
    STATUS_ERROR = "STATUS_ERROR"


class ApiRequest(BaseModel):
    pass


class ApiResult(BaseModel):
    result_id: str = ResultIds.STATUS_OK.value
    result_message: str = "OK"
    is_error: bool = False
    status_code: int | None = None


class Component(ApiRequest):
    id: str
    name: str
    description: str
    file_name: str | None
    parameter_info: str | None = None
    parameter_default: dict | None = None
    component_type: ComponentType
    input_types: list[str] | None = None
    output_types: list[str] | None = None


class RunResult(ApiResult):
    uuid: str | None = None
    run_id: str | None = None
    name: str | None = None
    group: str | None = None
    run_status: str | None = None
    run_type: RunType | None = None
    run_start_time: datetime | None = None
    run_end_time: datetime | None = None


class NamedLink(BaseModel):
    name: str | None = None
    url: str | None = None
    type: str | None = None

class RunResponses(ApiResult):
    runs: list[RunResult]


class ComponentSelection(ApiRequest):
    id: str
    parameters_value: dict | None


class Domain(ApiRequest):
    id: str
    name: str
    attributes: list[str]


class Selections(ApiResult):
    uuid: str | None = None
    name: str | None = None
    group: str | None = None
    run_status: str | None = None
    run_id: str | None = None
    run_type: RunType | None = RunType.MODEL_BIAS
    run_start_time: datetime | None = None
    run_end_time: datetime | None = None
    attributes: list[str] | None = None
    loader_model: ComponentSelection | None = None
    loader_data: ComponentSelection | None = None
    domain: str | None = None
    metrics: list[ComponentSelection] | None = None
    url_data: str | None = None
    url_model: str | None = None
    run_artifacts: list[str] | None = None
    result_links: list[NamedLink] | None = None
    step: int | None = 0


class Data(ApiRequest):
    attributes: list[str] | None = None
    matching_attributes: list[str] | None = None
    loaders: list[Component] | None = None
    domains: list[Domain] | None = None
    metrics: list[Component] | None = None


class WizardInformation(ApiResult):
    selections: Selections | None = None
    data: Data | None = None


class ComponentUrls(ApiRequest):
    yaml_file_url: str
    meta_yaml_file_url: str


class UserInfo(ApiRequest):
    username: str
    password: str
    email: str | None = None
    firstname: str | None = None
    lastname: str | None = None


class UserInfoResult(ApiRequest):
    user_id: str
    username: str
    email: str | None = None


class UserList(ApiResult):
    users: list[UserInfoResult] | None = None
