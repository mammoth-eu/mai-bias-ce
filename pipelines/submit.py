# This is a file for debug purposes
from kfp.client import Client

# KFP_FILE_SERVER_HOST = "http://localhost:8010"
KFP_FILE_SERVER_HOST = "http://kfp.local.exus.ai:8082"


def submit_default_pipeline() -> str:
    client = Client(host=KFP_FILE_SERVER_HOST)

    pipeline_yaml_path: str = "pipeline.yaml"

    pipeline_arguments = {
        "sensitive": ["marital"],
        "data_csv__params": {
            "path": "http://host.k3d.internal:5000/bank.csv",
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
        "model_onnx__params": {"path": "http://host.k3d.internal:5000/model.onnx"},
        "model_card__params": {},
    }

    print("GENERATED ACTION INFO FOR PIPELINES")
    print(pipeline_arguments)

    result = client.create_run_from_pipeline_package(
        pipeline_yaml_path,
        run_name="Temp",
        experiment_name="GroupTemp",
        arguments=pipeline_arguments,
        enable_caching=True,
    )

    print(result)
    print(result.run_id)
    return result.run_id


if __name__ == "__main__":
    submit_default_pipeline()
