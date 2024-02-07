import yaml
import os
from typing import Dict
from pydantic import BaseModel
from enum import Enum


class ComponentType(str, Enum):
    loader_data = "LOADER_DATA"
    loader_model = "LOADER_MODEL"
    metric = "METRIC"


class ComponentMeta(BaseModel):
    id: str
    name: str
    description: str
    parameter_info: str | None
    parameter_default: dict | None
    component_type: ComponentType
    input_types: list[str] | None
    output_types: list[str] | None


class YAMLHandler:
    def __init__(self, yaml_file):
        with open(yaml_file, "r") as f:
            self.config: Dict = yaml.safe_load(f)
        component_meta = ComponentMeta.model_validate(self.config)
        # Check loaded info
        print(f"ID: {component_meta.id}")
        print(f"Name: {component_meta.name}")
        print(f"Description: {component_meta.description}")
        print(f"Parameter info: {component_meta.parameter_info}")
        print(f"Parameter default: {component_meta.parameter_default}")
        print(f"Component type: {component_meta.component_type}")
        print(f"Input types: {component_meta.input_types}")
        print(f"Output types: {component_meta.output_types}")


def read_yaml_files(directory):
    loaders = []
    try:
        for file in os.listdir(directory):
            if file.endswith(".yaml"):
                loader = YAMLHandler(os.path.join(directory, file))
                loaders.append(loader)
    except Exception as e:
        print(e)
    return loaders


if __name__ == "__main__":
    read_yaml_files("component_metadata")
