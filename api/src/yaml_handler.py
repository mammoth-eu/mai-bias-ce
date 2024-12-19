import json

import yaml
import os
import requests
from urllib.parse import urlparse
from requests.exceptions import HTTPError, ConnectionError, Timeout, RequestException
from typing import Dict
from pathlib import Path
from .models import Component as ComponentMeta, ApiResult, ResultIds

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
                try:
                    yaml_handler = YAMLHandler()
                    loader = yaml_handler.load_yaml_file(os.path.join(directory, file))
                    loaders.append(loader)
                except Exception as e:
                    print('ERROR_COMPONENT:', e)
    except Exception as e:
        print(e)
    return loaders


def read_yaml_file(file_path: str):
    loaders = []
    try:
        yaml_handler = YAMLHandler()
        loader = yaml_handler.load_yaml_file(file_path)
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
    save_parsed_components_to_db(components)


def import_component(path: str):
    components = read_yaml_file(path)
    save_parsed_components_to_db(components)


def save_file(url) -> str:
    try:
        # Parse the URL to get the path
        parsed_url = urlparse(url).path
        file_name = os.path.basename(parsed_url)
        print(file_name)
        if "_meta" in file_name:
            destination = "/var/lib/components_metadata/" + file_name
        else:
            destination = "/var/lib/components_yaml/" + file_name
        response = requests.get(
            url, timeout=10
        )  # Timeout to avoid user waiting response for too long
        response.raise_for_status()
        with open(destination, "wb") as file:
            file.write(response.content)
        print(f"File downloaded successfully to {destination}")
    except HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}")
    except ConnectionError as conn_err:
        print(f"Error connecting to the server: {conn_err}")
    except Timeout as timeout_err:
        print(f"Request timed out: {timeout_err}")
    except RequestException as req_err:
        print(f"An error occurred: {req_err}")
    except Exception as err:
        print(f"An unexpected error occurred: {err}")
    return destination


def import_components_from_url(yaml_file, meta_yaml_file) -> ApiResult:
    try:
        save_file(yaml_file)
        meta_location = save_file(meta_yaml_file)
        import_component(meta_location)
    except Exception as err:
        print(f"An unexpected error occurred: {err}")
        return ApiResult(
            is_error=True,
            result_message=f"An unexpected error occurred: {err}",
            result_id=ResultIds.STATUS_ERROR.value,
        )
    return ApiResult()


if __name__ == "__main__":
    import_components()
