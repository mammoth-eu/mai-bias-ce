import os
import re
import subprocess
from datetime import datetime
import json
import jinja2
from IPython.display import HTML

import requests
from kfp.client import Client
from kfp.components import load_component_from_file


from dataclasses import dataclass, field

from kfp.dsl.yaml_component import YamlComponent

from .config.config import KFP_V1_API_RUN, KFP_INSTANCE, KFP_FILE_SERVER_HOST, MINIO_KFP_STORAGE_URL
from .models import Selections, NamedLink

from .kfp_utils import generate_pipeline_function, create_pipeline_body

COMPONENTS_YAMLS_DIR = "/var/lib/components_yaml/"
SENSITIVE_ATTRIBUTES_PARAM_NAME = "sensitive"


@dataclass
class RunResults:
    artifacts: list[str] = field(default_factory=list)
    run_id: str | None = None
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
        pipeline_content += '\n\ncompiler.Compiler().compile(pipeline, "/var/lib/pipelines/pipeline.yaml")'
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
        pipeline_passed_arguments[f"{metric_component.id}__params"] = (
            metric_component.parameters_value
        )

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
        pipeline_arguments[f"{metric_component.id}__params"] = (
            metric_component.parameters_value
        )

    # print("Experiments")
    # print(client.list_experiments())
    print("GENERATED ACTION INFO FOR PIPELINES")
    print(pipeline_arguments)


    # Replace external minio URL with internal one for the pipeline
    for key, value in pipeline_arguments.items():
        print(f"Key: {key}, Value: {value}")
        if isinstance(value, dict):
            print(f"Value is dict: {value}")
            for inkey, invalue in value.items():
                print(f"Key: {inkey}, Value: {invalue}")
                if isinstance(invalue, str):
                    print(f"Value is string: {invalue}")
                    pipeline_arguments[key][inkey] = invalue.replace(
                        MINIO_KFP_STORAGE_URL,
                        "http://minio-service:9000",
                    ) 
            
    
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


def get_kfp_runs() -> list[RunResults]:
    datetime_pattern = "%Y-%m-%dT%H:%M:%SZ"
    # Initialize the KFP client
    client = Client(host=client_address)

    # Get the list of runs
    runs = client.list_runs(page_size=1000, sort_by="created_at desc")

    all_run_results = []

    # # Print the details of each run
    for run in runs.runs:
        run_results = RunResults(artifacts=[])
        print(f"Run ID: {run.run_id}")
        print(f"Name: {run.display_name}")
        print(f"Status: {run.state}")
        print(f"Created At: {run.created_at}")
        print(f"Scheduled At: {run.scheduled_at}")
        print(f"Finished At: {run.finished_at}")
        run_results.run_id = run.run_id
        # run_results.run_start_time = datetime.strptime(run.scheduled_at, datetime_pattern)
        # run_results.run_end_time = datetime.strptime(run.finished_at, datetime_pattern)
        run_results.run_start_time = run.scheduled_at
        run_results.run_end_time = run.finished_at
        run_results.run_status = run.state.title() if run.state != None else ""
        all_run_results.append(run_results)
        print("-" * 40)
        # print(f"Run: {run}")

    return all_run_results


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


def extract_pod_name(log_path):
    """
    Extract the pod name from a log path using regex.

    Args:
        log_path (str): The log path containing the pod name

    Returns:
        str: The extracted pod name or None if not found
    """
    # Define the regex pattern to match the pod name
    pattern = r"artifacts/([^/]+/\d+/\d+/\d+/([^/]+))/main\.log"

    # Search for the pattern in the log path
    match = re.search(pattern, log_path)

    # Return the pod name if found
    if match:
        return match.group(2)  # group 2 contains just the pod name

    return None


def get_kfp_workflow_nodes(run_id):
    """
    Fetch Kubeflow Pipeline run data from the API and extract workflow nodes information.

    Args:
        run_id (str): The run ID to fetch data for

    Returns:
        dict: The extracted workflow nodes data or None if an error occurred
    """
    # Construct the API URL with the provided run ID
    api_url = f"{client_address}/apis/v1beta1/runs/{run_id}"

    try:
        # Make GET request to the KFP API
        response = requests.get(api_url)

        # Raise an exception for HTTP errors
        response.raise_for_status()

        # Parse the JSON response
        json_response_run = response.json()

        # Extract workflow nodes information using the specified path
        workflow_manifest_str = json_response_run.get("pipeline_runtime", {}).get(
            "workflow_manifest", ""
        )

        # Check if workflow_manifest is a string (it often is in the KFP API)
        if isinstance(workflow_manifest_str, str):
            workflow_manifest = json.loads(workflow_manifest_str)
        else:
            workflow_manifest = workflow_manifest_str

        # Extract status.nodes from the workflow manifest
        nodes = workflow_manifest.get("status", {}).get("nodes", {})

        return nodes

    except requests.exceptions.RequestException as e:
        print(f"Error making API request: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON response: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None


def get_logs_from_nodes(nodes_data, run_id) -> list[NamedLink]:
    """
    Extract log information from nodes data and return an array of log objects.

    Args:
        nodes_data (dict): The workflow nodes data

    Returns:
        list: Array of NamedLink objects with the structure {"name": "", "url": "", "type": "log"}
    """
    logs = []

    # Base URL for logs
    base_log_url = client_address + "/k8s/pod/logs?podname={}&podnamespace=kubeflow"

    for node_id, node in nodes_data.items():
        # Skip nodes without outputs
        if "outputs" not in node:
            continue

        # Skip nodes without artifacts in outputs
        if "artifacts" not in node["outputs"]:
            continue

        # Get the display name for this node
        display_name = node.get("displayName", "Unknown")

        # Look for log artifacts
        for artifact in node["outputs"]["artifacts"]:
            # Check if the artifact has an s3 key field
            if "s3" in artifact and "key" in artifact["s3"]:
                # Extract pod name from the log path
                pod_name = extract_pod_name(artifact["s3"]["key"])

                if pod_name:
                    # Create the log URL
                    log_url = base_log_url.format(pod_name) + f"&runid={run_id}"

                    # Add log info to the results
                    logs.append(NamedLink(name=display_name, url=log_url, type="log"))
    return logs


def extract_artifacts_info(run_data):
    """
    Extract information from run_data and create a new JSON object with the structure:
    {"artifacts": []} containing id, name, displayName, type, and inputs.

    Args:
        run_data (dict): The original KFP workflow nodes data

    Returns:
        dict: A structured dictionary with artifacts information
    """
    artifacts = []

    for node_id, node_info in run_data.items():
        # Extract the base fields
        artifact_info = {
            "id": node_info.get("id", ""),
            "name": node_info.get("name", ""),
            "displayName": node_info.get("displayName", ""),
            "type": node_info.get("type", ""),
        }

        # Only include inputs if they exist
        if "inputs" in node_info:
            artifact_info["inputs"] = node_info["inputs"]

        artifacts.append(artifact_info)

    return {"artifacts": artifacts}


def extract_uris_from_dag_inputs(json_data):
    """
    Process a JSON object to extract URIs from DAG artifacts with pod-spec-patch inputs.

    Args:
        json_data (dict): The input JSON object

    Returns:
        dict: A new JSON object with extracted displayName and uris
    """
    result = {"outputs": []}

    # Ensure artifacts array exists
    if "artifacts" not in json_data:
        return result

    print(json_data)
    # Iterate over all artifacts
    for artifact in json_data["artifacts"]:
        # Check if artifact is of type "DAG" and has "inputs"
        if artifact.get("type") == "DAG" and "inputs" in artifact:
            # Look for pod-spec-patch parameter in inputs
            if "parameters" in artifact["inputs"]:
                for param in artifact["inputs"]["parameters"]:
                    if param.get("name") == "pod-spec-patch" and "value" in param:
                        try:
                            print(param["value"])
                            # Parse the pod-spec-patch value as JSON
                            pod_spec = json.loads(param["value"])

                            # print(f"Pod spec: {pod_spec}")

                            for internal_item in pod_spec["containers"]:
                                # print(f"Internal item: {internal_item}")
                                for command in internal_item["command"]:
                                    # print(f"Command: {command}")
                                    try:
                                        # Parse the pod-spec-patch value as JSON
                                        print(f"Command: {command}")
                                        common_spec = json.loads(command)
                                        # print(f"Common spec: {common_spec}")
                                        # Check if the expected path exists
                                        if (
                                            "outputs" in common_spec
                                            and "artifacts" in common_spec["outputs"]
                                            and "output"
                                            in common_spec["outputs"]["artifacts"]
                                            and "artifacts"
                                            in common_spec["outputs"]["artifacts"][
                                                "output"
                                            ]
                                        ):

                                            # Extract display name from the artifact
                                            display_name = artifact.get(
                                                "displayName", "Unknown"
                                            )

                                            # Extract URIs from the artifacts array
                                            uris = []
                                            for output_artifact in common_spec[
                                                "outputs"
                                            ]["artifacts"]["output"]["artifacts"]:
                                                if "uri" in output_artifact:
                                                    uris.append(output_artifact["uri"])

                                            # Add to result if uris were found
                                            if uris:
                                                result["outputs"].append(
                                                    {
                                                        "displayName": display_name,
                                                        "uris": uris,
                                                    }
                                                )
                                    except json.JSONDecodeError:
                                        # Skip if common_spec value is not valid JSON
                                        print(
                                            "Skipping command due to JSON decode error"
                                        )
                                        continue
                                    except TypeError:
                                        # Skip if type error occurs
                                        continue
                        except json.JSONDecodeError:
                            # Skip if pod-spec-patch value is not valid JSON
                            continue

    return result


def transform_json_to_artifacts(input_json):
    """
    Transform input JSON with 'outputs' array to an array of artifact objects.

    Args:
        input_json (dict): Input JSON containing an 'outputs' array

    Returns:
        list: Array of dictionaries with the structure {"name": "", "url": "", "type": "artifact"}
    """
    result = []

    # Get the outputs array from the input JSON
    outputs = input_json.get("outputs", [])

    # Iterate through each entry in the outputs array
    for output in outputs:
        display_name = output.get("displayName", "")
        uris = output.get("uris", [])

        # For each URI in the uris array, create a new artifact object
        for uri in uris:
            # Replace the minio URL with the file client address
            uri = uri.replace(
                "minio://mlpipeline/",
                file_client_address + "/artifacts/minio/mlpipeline/",
            )
            named_link = NamedLink(name=display_name, url=uri, type="artifact")
            result.append(named_link)

    return result


def get_artifact_results_and_logs_for_run(run_id: str) -> list[NamedLink]:
    """
    Fetch artifacts and logs for a specific run ID.

    Args:
        run_id (str): The run ID to fetch artifacts and logs for

    Returns:
        dict: A dictionary containing artifacts and logs information
    """
    # Get the workflow nodes data
    workflow_nodes = get_kfp_workflow_nodes(run_id)

    if not workflow_nodes:
        return {"artifacts": [], "logs": []}

    # Extract artifacts information
    artifacts_info = extract_artifacts_info(workflow_nodes)

    # Extract URIs from DAG inputs
    uris_info_dict = extract_uris_from_dag_inputs(artifacts_info)
    uris_info = transform_json_to_artifacts(uris_info_dict)

    # Get the logs from the nodes
    logs_info = get_logs_from_nodes(workflow_nodes, run_id)
    # Combine artifacts and logs
    uris_info.extend(logs_info)

    return uris_info


def fetch_run_details(run_id=None):
    """
    Fetch run details from the Kubeflow Pipelines API.

    Args:
        run_id (str, optional): The ID of the run to fetch. If not provided,
                               uses the default run ID from the URL.

    Returns:
        dict: The parsed JSON response from the API

    Raises:
        RequestException: If the API request fails
        ValueError: If the response is not valid JSON
    """
    # Use the provided run_id or the default one
    if run_id is None:
        run_id = "67d1ab08-6fe2-435c-89b2-3aed3339c34f"

    # Construct the API URL
    api_url = f"{client_address}/apis/v2beta1/runs/{run_id}"

    try:
        # Make the GET request to the API
        response = requests.get(api_url, timeout=30)

        # Check if the request was successful
        response.raise_for_status()

        # Parse and return the JSON response
        return response.json()

    except requests.RequestException as e:
        print(f"Error fetching data from the API: {e}")
        raise

    except ValueError as e:
        print(f"Error parsing JSON response: {e}")
        raise


def extract_task_details(run_details=None):
    """
    Extract task_details from the API response and format it as requested.

    Args:
        run_details (dict, optional): The run details from the API.
                                    If None, calls fetch_run_details() to get the data.

    Returns:
        dict: Dictionary with format {"task_details": []} containing the extracted task details

    Raises:
        KeyError: If the task_details key is not found in the API response
        Exception: Any exception that might occur during data fetching
    """
    try:
        # Get run details if not provided
        if run_details is None:
            run_details = fetch_run_details()

        # Extract the task_details array
        if (
            "run_details" in run_details
            and "task_details" in run_details["run_details"]
        ):
            task_details = run_details["run_details"]["task_details"]
            return {"task_details": task_details}
        else:
            raise KeyError("Could not find task_details in the API response")

    except KeyError as e:
        print(f"Error extracting task details: {e}")
        # Return empty task_details if not found
        return {"task_details": []}

    except Exception as e:
        print(f"Error processing API response: {e}")
        raise


def parse_task_details(task_details_json):
    # Parse the JSON data
    # data = json.loads(task_details_json)
    data = task_details_json

    # Create the new format
    result = {"run_status": []}

    # Extract the required fields from each task
    for task in data["task_details"]:
        task_status = {
            "display_name": task["display_name"],
            "create_time": task["create_time"],
            "start_time": task["start_time"],
            "end_time": task["end_time"],
            "state": task["state"],
        }
        result["run_status"].append(task_status)

    return result


def generate_task_status_html(status_data):
    """
    Generate an HTML representation of the task status data.

    Args:
        status_data (dict): The parsed task status data with run_status array

    Returns:
        IPython.display.HTML: HTML representation for display in notebook
    """
    # Create Jinja2 template
    template_str = """
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            .container {
                font-family: Arial, sans-serif;
                max-width: 100%;
                margin: 0 auto;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin-bottom: 20px;
            }
            th, td {
                padding: 8px 12px;
                text-align: left;
                border: 1px solid #ddd;
            }
            th {
                background-color: #f2f2f2;
                position: sticky;
                top: 0;
            }
            tr:nth-child(even) {
                background-color: #f9f9f9;
            }
            .success {
                background-color: #d4edda !important;
                color: #155724;
            }
            .failed {
                background-color: #f8d7da !important;
                color: #721c24;
            }
            .timestamp {
                font-family: monospace;
                white-space: nowrap;
            }
            .task-name {
                font-weight: bold;
            }
            .summary {
                display: flex;
                margin-bottom: 20px;
                justify-content: space-between;
            }
            .summary-box {
                padding: 15px;
                border-radius: 5px;
                flex: 1;
                margin-right: 10px;
                text-align: center;
            }
            .duration {
                white-space: nowrap;
            }
        </style>
        <meta http-equiv="refresh" content="2">
    </head>
    <body>
        <div class="container">
            <h1>Run Status</h1>
            
            <div class="summary">
                <div class="summary-box" style="background-color: #f2f2f2;">
                    <h3>Total Tasks</h3>
                    <p>{{ tasks|length }}</p>
                </div>
                <div class="summary-box" style="background-color: #d4edda;">
                    <h3>Succeeded</h3>
                    <p>{{ succeeded_count }}</p>
                </div>
                <div class="summary-box" style="background-color: #f8d7da;">
                    <h3>Failed</h3>
                    <p>{{ failed_count }}</p>
                </div>
                <div class="summary-box" style="background-color: #fff3cd;">
                    <h3>Other States</h3>
                    <p>{{ other_count }}</p>
                </div>
                <div class="summary-box" style="background-color: #d1ecf1;">
                    <h3>Total Duration</h3>
                    <p>{{ total_duration }}</p>
                </div>
            </div>
            
            <table>
                <thead>
                    <tr>
                        <th>Task Name</th>
                        <th>State</th>
                        <th>Create Time</th>
                        <th>Start Time</th>
                        <th>End Time</th>
                        <th>Duration</th>
                    </tr>
                </thead>
                <tbody>
                    {% for task in tasks %}
                    <tr class="{{ 'success' if task.state == 'SUCCEEDED' else 'failed' if task.state == 'FAILED' else '' }}">
                        <td class="task-name">{{ task.display_name }}</td>
                        <td>{{ task.state }}</td>
                        <td class="timestamp">{{ task.create_time }}</td>
                        <td class="timestamp">{{ task.start_time }}</td>
                        <td class="timestamp">{{ task.end_time }}</td>
                        <td class="duration">{{ task.duration }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </body>
    </html>
    """

    # Prepare the data for the template
    tasks = status_data["run_status"]

    # Calculate durations and other metrics
    for task in tasks:
        start = datetime.fromisoformat(task["start_time"].replace("Z", "+00:00"))
        end = datetime.fromisoformat(task["end_time"].replace("Z", "+00:00"))
        duration = end - start
        # Format duration as minutes:seconds
        total_seconds = duration.total_seconds()
        minutes = int(total_seconds // 60)
        seconds = int(total_seconds % 60)
        if minutes >= 0 and seconds >= 0:
            task["duration"] = f"{minutes}m {seconds}s"
        else:
            task["duration"] = f"N/A"

    # Sort tasks by start time
    tasks.sort(
        key=lambda x: datetime.fromisoformat(x["start_time"].replace("Z", "+00:00"))
    )

    # Calculate summary statistics
    succeeded_count = sum(1 for task in tasks if task["state"] == "SUCCEEDED")
    failed_count = sum(1 for task in tasks if task["state"] == "FAILED")
    other_count = len(tasks) - succeeded_count - failed_count

    # Calculate total pipeline duration
    if tasks:
        earliest_start = min(
            datetime.fromisoformat(task["start_time"].replace("Z", "+00:00"))
            for task in tasks
        )
        latest_end = max(
            datetime.fromisoformat(task["end_time"].replace("Z", "+00:00"))
            for task in tasks
        )
        total_duration = latest_end - earliest_start
        total_minutes = int(total_duration.total_seconds() // 60)
        total_seconds = int(total_duration.total_seconds() % 60)
        if total_minutes >= 0 and total_seconds >= 0:
            total_duration_str = f"{total_minutes}m {total_seconds}s"
        else:
            total_duration_str = "N/A"
    else:
        total_duration_str = "N/A"

    # Render the template
    template = jinja2.Template(template_str)
    html_content = template.render(
        tasks=tasks,
        succeeded_count=succeeded_count,
        failed_count=failed_count,
        other_count=other_count,
        total_duration=total_duration_str,
    )

    return HTML(html_content)


# def display_task_status(status_data=None):
#     """
#     Display the task status in HTML format.

#     Args:
#         status_data (dict, optional): The task status data. If None, calls parse_task_details()
#                                      to get the data. Defaults to None.
#     """
#     if status_data is None:
#         # Assume parse_task_details is defined elsewhere
#         status_data = parse_task_details()

#     html_output = generate_task_status_html(status_data)
#     return html_output


def get_run_status_progress(run_id: str):
    """
    Get the run status and progress for a specific run ID.

    Args:
        run_id (str): The run ID to fetch status for

    Returns:
        HTML ready content: HTML representation of the run status
    """
    # Fetch the run details
    run_details = fetch_run_details(run_id)

    # Extract task details
    task_details = extract_task_details(run_details)

    # Parse the task details
    parsed_data = parse_task_details(task_details)

    # Generate HTML output
    html_output = generate_task_status_html(parsed_data)

    return html_output


if __name__ == "__main__":
    get_run_artifacts_from_kfp("54b68553-6a54-428f-aec0-658d520fa1f2")
