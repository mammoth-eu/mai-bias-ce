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


class Component(BaseModel):
    id: str
    name: str
    description: str
    file_name: str | None
    parameter_info: str | None
    parameter_default: dict | None
    component_type: ComponentType
    input_types: list[str] | None
    output_types: list[str] | None


class RunResult(BaseModel):
    uuid: str | None = None
    run_id: str | None = None
    name: str | None = None
    group: str | None = None
    run_status: str | None = None
    run_type: RunType | None = None
    run_start_time: datetime | None = None
    run_end_time: datetime | None = None


class RunResponses(BaseModel):
    runs: list[RunResult]


class ComponentSelection(BaseModel):
    id: str
    parameters_value: dict | None


class Domain(BaseModel):
    id: str
    name: str
    attributes: list[str]


class Selections(BaseModel):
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
    step: int | None = 0


class Data(BaseModel):
    attributes: list[str] | None = None
    loaders: list[Component] | None = None
    domains: list[Domain] | None = None
    metrics: list[Component] | None = None


class WizardInformation(BaseModel):
    selections: Selections | None = None
    data: Data | None = None


class ApiResult(BaseModel):
    result_id: str = ""
    result_message: str
    is_error: bool = False
