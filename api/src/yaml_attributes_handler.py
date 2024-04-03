import json

import yaml
import os
from typing import Dict
from .models import Domain as DomainMeta

from .dbops import ConfigDbHandler


class YAMLAttributesHandler:
    def __init__(self):
        self.config: Dict = {}

    def load_yaml_file(self, yaml_file) -> DomainMeta:
        with open(yaml_file, "r") as f:
            self.config: Dict = yaml.safe_load(f)
        domain_meta = DomainMeta.model_validate(self.config)
        domain_json = domain_meta.model_dump_json()
        print(f"Json data {domain_json}")
        dict_data = json.loads(domain_json)
        domain_meta = DomainMeta.model_validate(dict_data)
        # Check loaded info
        print(f"ID: {domain_meta.id}")
        print(f"Name: {domain_meta.name}")
        for attribute in domain_meta.attributes:
            print(f"Attribute: {attribute}")
        return domain_meta


def read_yaml_files(directory):
    found_domains = []
    try:
        for file in os.listdir(directory):
            if file.endswith(".yaml"):
                yaml_handler = YAMLAttributesHandler()
                loader = yaml_handler.load_yaml_file(os.path.join(directory, file))
                found_domains.append(loader)
    except Exception as e:
        print(e)
    return found_domains


def save_parsed_domains_to_db(domains: list[DomainMeta]):
    db_handler = ConfigDbHandler()
    db_handler.connect_to_db()
    db_handler.add_domains(domains)
    db_handler.disconnect_db()


def import_attributes():
    domains = read_yaml_files("/var/lib/domains_metadata")
    # domains = read_yaml_files("./src/domains_metadata")
    save_parsed_domains_to_db(domains)


if __name__ == "__main__":
    import_attributes()
