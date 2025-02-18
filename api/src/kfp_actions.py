import os
import re
import subprocess
from datetime import datetime

import requests
from kfp.client import Client
from kfp.components import load_component_from_file


from dataclasses import dataclass

from kfp.dsl.yaml_component import YamlComponent

from .config.config import KFP_V1_API_RUN, KFP_INSTANCE, KFP_FILE_SERVER_HOST
from .models import (
    Selections,
)

from .kfp_utils import generate_pipeline_function, create_pipeline_body

COMPONENTS_YAMLS_DIR = "/var/lib/components_yaml/"
SENSITIVE_ATTRIBUTES_PARAM_NAME = "sensitive"


@dataclass
class RunResults:
    artifacts: list[str]
    run_status: str | None = None
    run_start_time: datetime | None = None
    run_end_time: datetime | None = None


# v1_api_run_url = "http://host.docker.internal:8010/apis/v1beta1/runs/"
# client_address: str = "http://host.docker.internal:8010"
v1_api_run_url = KFP_V1_API_RUN
client_address: str = KFP_INSTANCE
file_client_address: str = KFP_FILE_SERVER_HOST

# define the pattern to match
pattern = r"minio[^\\]*\\"


def get_component_path_from_name(component_name: str) -> str:
    path = os.path.join(COMPONENTS_YAMLS_DIR, f"{component_name}.yaml")
    print(f"Component path is: {path}")
    return path


def load_component_from_yaml_path(component_path: str) -> YamlComponent:
    print(f"Loading component from path: {component_path}")
    component = load_component_from_file(component_path)
    return component


def get_yaml_component_from_name(component_name: str) -> YamlComponent:
    component_path = get_component_path_from_name(component_name)
    return load_component_from_yaml_path(component_path)


def create_pipeline_function(
    pipeline_name: str, components: list[YamlComponent]
) -> str:
    pipeline_function = generate_pipeline_function(pipeline_name, components)
    pipeline_function += create_pipeline_body(components)
    print(f"Pipeline function: {pipeline_function}")
    return pipeline_function


def create_pipeline_file_imports(selections: Selections) -> str:
    file_imports_content = (
        "from typing import Dict, List\nfrom kfp import compiler, components, dsl\n\n"
    )
    file_imports_content += (
        f"{selections.loader_model.id} = components.load_component_from_file"
        f'("/var/lib/components_yaml/{selections.loader_model.id}.yaml")\n'
    )
    file_imports_content += (
        f"{selections.loader_data.id} = components.load_component_from_file"
        f'("/var/lib/components_yaml/{selections.loader_data.id}.yaml")\n'
    )
    for metric_component in selections.metrics:
        file_imports_content += (
            f"{metric_component.id} = components.load_component_from_file"
            f'("/var/lib/components_yaml/{metric_component.id}.yaml")\n\n'
        )
    print(f"File Import Contents: {file_imports_content}")
    return file_imports_content


def create_pipeline(selections: Selections) -> str:
    try:
        # Do actions for creation here
        components_list = [
            get_yaml_component_from_name(selections.loader_model.id),
            get_yaml_component_from_name(selections.loader_data.id),
        ]
        for metric_components in selections.metrics:
            components_list.append(get_yaml_component_from_name(metric_components.id))
        print(f"Components list size: {len(components_list)}")
        pipeline_content = create_pipeline_file_imports(selections)
        pipeline_content += create_pipeline_function(selections.name, components_list)
        pipeline_content += (
            '\n\ncompiler.Compiler().compile(pipeline, "/var/lib/pipelines/pipeline.yaml")'
        )
        return pipeline_content
    except Exception as e:
        print(f"Error during pipeline creation: {str(e)}")
        raise RuntimeError("Failed to create pipeline") from e


def create_pipeline_yaml(selections: Selections) -> str:
    create_pipeline_file_imports(selections)
    pipeline_content = create_pipeline(selections)
    print(f"Pipeline TOTAL content: {pipeline_content}")

    with open("/var/lib/pipelines/pipeline.py", "w") as f:
        f.write(pipeline_content)
        f.flush()

    pipeline_passed_arguments = {
        SENSITIVE_ATTRIBUTES_PARAM_NAME: selections.attributes,
        f"{selections.loader_model.id}__params": selections.loader_model.parameters_value,
        f"{selections.loader_data.id}__params": selections.loader_data.parameters_value,
    }
    for metric_component in selections.metrics:
        pipeline_passed_arguments[
            f"{metric_component.id}__params"
        ] = metric_component.parameters_value

    print("Pipeline arguments")
    print(pipeline_passed_arguments)

    run_result = subprocess.run(["python", "/var/lib/pipelines/pipeline.py"])
    if run_result != 0:
        print("Error running pipeline COMMAND LINE")

    return "/var/lib/pipelines/pipeline.yaml"


def submit_default_pipeline(selections: Selections) -> str:
    client = Client(host=client_address)

    pipeline_yaml_path: str = create_pipeline_yaml(selections)

    pipeline_arguments = {
        SENSITIVE_ATTRIBUTES_PARAM_NAME: selections.attributes,
        f"{selections.loader_data.id}__params": selections.loader_data.parameters_value,
        f"{selections.loader_model.id}__params": selections.loader_model.parameters_value,
    }
    for metric_component in selections.metrics:
        pipeline_arguments[
            f"{metric_component.id}__params"
        ] = metric_component.parameters_value

    # print("Experiments")
    # print(client.list_experiments())
    print("GENERATED ACTION INFO FOR PIPELINES")
    print(pipeline_arguments)

    print(f"Pipeline yaml path: {pipeline_yaml_path}")

    try:
        result = client.create_run_from_pipeline_package(
            pipeline_yaml_path,
            run_name=selections.name,
            experiment_name=selections.group,
            arguments=pipeline_arguments,
            enable_caching=False,
        )
    except Exception as e:
        print(result)
        print(repr(e))
        raise Exception("Failed to submit pipeline for execution to execution engine.")

    print(result)
    print(result.run_id)
    return result.run_id


def get_run_artifacts_from_kfp(run_id: str) -> RunResults:
    datetime_pattern = "%Y-%m-%dT%H:%M:%SZ"
    error_message = "Error getting run info"
    # Make a GET request and store the response
    response = requests.get(v1_api_run_url + run_id)
    run_results: RunResults = RunResults(artifacts=[])

    if response.status_code == 200:
        data = response.json()
        workflow_text = data["pipeline_runtime"]["workflow_manifest"]
        print(data["pipeline_runtime"]["workflow_manifest"])
        matches = re.findall(pattern, workflow_text)
        print("Artifacts")
        print(matches)
        artifact_links = []
        for item in matches:
            transformed_artifact_link = item.replace(
                "minio://mlpipeline/",
                file_client_address + "/artifacts/minio/mlpipeline/",
            ).replace("\\", "")
            if transformed_artifact_link not in artifact_links:
                artifact_links.append(transformed_artifact_link)
        print("Artifact Links")
        print(artifact_links)

        run_results.artifacts = artifact_links
        try:
            print(f"Start data: {data['run']['scheduled_at']}")
            print(
                f"Start: {datetime.strptime(data['run']['scheduled_at'], datetime_pattern)}"
            )
            print(f"End data: {data['run']['finished_at']}")
            print(
                f"End: {datetime.strptime(data['run']['finished_at'], datetime_pattern)}"
            )
            print(f"Status data: {data['run']['status']}")
            run_results.run_start_time = datetime.strptime(
                data["run"]["scheduled_at"], datetime_pattern
            )
            run_results.run_end_time = datetime.strptime(
                data["run"]["finished_at"], datetime_pattern
            )
            run_results.run_status = data["run"]["status"]
        except Exception as e:
            print(error_message)
            print(repr(e))
            run_results.run_status = error_message
    else:
        print("Something went wrong. Status code:", response.status_code)
        run_results.artifacts = ["An error occurred trying to get results"]
        run_results.run_status = error_message
    return run_results


if __name__ == "__main__":
    get_run_artifacts_from_kfp("54b68553-6a54-428f-aec0-658d520fa1f2")
