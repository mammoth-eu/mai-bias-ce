import re
from datetime import datetime

import requests
from kfp.client import Client

from dataclasses import dataclass


@dataclass
class RunResults:
    artifacts: list[str]
    run_status: str | None = None
    run_start_time: datetime | None = None
    run_end_time: datetime | None = None


# v1_api_run_url = "http://kfp.local.exus.ai:8010/apis/v1beta1/runs/"
# client_address: str = "http://kfp.local.exus.ai:8010"
v1_api_run_url = "http://host.docker.internal:8010/apis/v1beta1/runs/"
client_address: str = "http://host.docker.internal:8010"

# define the pattern to match
pattern = r"minio.*?\\"


def submit_default_pipeline() -> str:
    client = Client(host=client_address)

    result = client.create_run_from_pipeline_package(
        "src/fairdemo_pipeline.yaml",
        arguments={
            "url_to_csv": "http://host.k3d.internal:5000/bank.csv",
            "url_to_model": "http://host.k3d.internal:5000/model.onnx",
            "sensitive_attributes": ["marital"],
            "loader_data_params": {
                "delimiter": ";",
                "on_bad_lines": "skip",
                "numeric": ["age", "duration", "campaign", "pdays", "previous"],
                "categorical": [
                    "job",
                    "marital",
                    "education",
                    "default",
                    "housing",
                    "loan",
                    "contact",
                    "poutcome",
                ],
                "labels": "y",
            },
        },
        enable_caching=True,
    )

    print(result)
    return result.run_id


def get_run_artifacts_from_kfp(run_id: str) -> RunResults:
    datetime_pattern = "%Y-%m-%dT%H:%M:%SZ"
    # Make a GET request and store the response
    response = requests.get(v1_api_run_url + run_id)
    run_results = RunResults

    if response.status_code == 200:
        data = response.json()
        workflow_text = data["pipeline_runtime"]["workflow_manifest"]
        print(data["pipeline_runtime"]["workflow_manifest"])
        matches = re.findall(pattern, workflow_text)
        print("Artifacts")
        print(matches)
        artifact_links = []
        for item in matches:
            artifact_links.append(
                item.replace(
                    "minio://mlpipeline/",
                    client_address + "/artifacts/minio/mlpipeline/",
                ).replace("\\", "")
            )
        print("Artifact Links")
        print(artifact_links)
        if len(artifact_links) == 0:
            # TODO: Check hardcoded value
            artifact_links.append(
                "http://kfp.local.exus.ai:8010/artifacts/minio/mlpipeline/v2/artifacts/fairdemo-pipeline-new/0c9df7a2-7dcd-447f-8338-1df289453c27/new-metric/output"
            )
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
            print("Error getting run info")
            print(repr(e))
            run_results.run_status = "Error getting run info"
    else:
        print("Something went wrong. Status code:", response.status_code)
        run_results.artifacts = ["An error occurred trying to get results"]
        run_results.run_status = "Error getting run info"
    return run_results


if __name__ == "__main__":
    get_run_artifacts_from_kfp("54b68553-6a54-428f-aec0-658d520fa1f2")
