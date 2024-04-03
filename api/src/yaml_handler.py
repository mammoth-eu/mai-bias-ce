import json

import yaml
import os
from typing import Dict
from pathlib import Path
from .models import Component as ComponentMeta

from .dbops import ConfigDbHandler


class YAMLHandler:
    def __init__(self):
        self.config: Dict = {}

    def load_yaml_file(self, yaml_file) -> ComponentMeta:
        with open(yaml_file, "r") as f:
            self.config: Dict = yaml.safe_load(f)
        self.config["file_name"] = Path(yaml_file).stem.replace("_meta", "")
        component_meta = ComponentMeta.model_validate(self.config)
        component_json = component_meta.model_dump_json()
        print(f"Json data {component_json}")
        dict_data = json.loads(component_json)
        component_meta = ComponentMeta.model_validate(dict_data)
        # Check loaded info
        print(f"File_name: {Path(yaml_file).stem}")
        print(f"File_component_name: {component_meta.file_name}")
        print(f"ID: {component_meta.id}")
        print(f"Name: {component_meta.name}")
        print(f"Description: {component_meta.description}")
        print(f"Parameter info: {component_meta.parameter_info}")
        print(f"Parameter default: {component_meta.parameter_default}")
        print(f"Component type: {component_meta.component_type}")
        print(f"Input types: {component_meta.input_types}")
        print(f"Output types: {component_meta.output_types}")
        return component_meta


def read_yaml_files(directory):
    loaders = []
    try:
        for file in os.listdir(directory):
            if file.endswith(".yaml"):
                yaml_handler = YAMLHandler()
                loader = yaml_handler.load_yaml_file(os.path.join(directory, file))
                loaders.append(loader)
    except Exception as e:
        print(e)
    return loaders


def save_parsed_components_to_db(components: list[ComponentMeta]):
    db_handler = ConfigDbHandler()
    db_handler.connect_to_db()
    db_handler.add_components(components)
    db_handler.disconnect_db()


def import_components():
    components = read_yaml_files("/var/lib/components_metadata")
    # components = read_yaml_files("./src/components_metadata")
    save_parsed_components_to_db(components)


if __name__ == "__main__":
    import_components()
