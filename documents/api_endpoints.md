# API Endpoints

Here you can find documentation regarding the API endpoints used mostly for UI
interface, front end website.

Updated information can be found in the
[API documentation](https://localhost:8000/docs)

## Wizard endpoints

- GET /wizard/databias/model/{uuid}
- GET /wizard/databias/data/{uuid}
- GET /wizard/databias/attributes/{uuid}
- GET /wizard/databias/metric/{uuid}
- GET /wizard/databias/overview/{uuid}
- GET /wizard/databias/submit/{uuid}
- GET /wizard/databias/results/{uuid}
- GET /wizard/databias/runs
- POST /wizard/store/{uuid}
- POST /wizard/users/add
- POST /wizard/import/component
- GET /wizard/users/get
- GET /wizard/users/delete/{user_id}
- GET /wizard/databias/resultlinks/{uuid}
- GET /wizard/databias/status/{uuid}

First version sample json message

### Response examples

GET /wizard/databias/model/{uuid}

```json
{
  "selections": {
    "uuid": "1a674452-a6ca-4c57-a5a2-4d30b12cfd55",
    "name": "Fairness Analysis 2",
    "group": "Group A",
    "attributes": [
      "age",
      "sex"
    ],
    "loader_model": {
      "id": "loader_onnx",
      "parameters_value": {}
    },
    "loader_data": {
      "id": "loader_csvdataset",
      "parameters_value": {
        "on_bad_lines": "skip",
        "delimiter": ";"
      }
    },
    "domain": "finance",
    "metrics": [
      {
        "id": "metric_fairdemo",
        "parameters_value": {}
      }
    ],
    "url_data": "http://www.sampleurl.com",
    "url_model": "http://www.samplemodelurl.com"
  },
  "data": {
    "loaders": [
      {
        "id": "loader_onnx",
        "name": "ONNX model Loader",
        "description": "Loads an ONNX model from a file available at a URL",
        "file_name": "load_model_onnx",
        "parameter_info": "No parameters needed.",
        "parameter_default": {},
        "component_type": "LOADER_MODEL",
        "input_types": [
          "CSVDataset"
        ],
        "output_types": [
          "ONNXModel"
        ]
      }
    ]
  }
}
```

GET /wizard/databias/data/{uuid}

```json
{
  "selections": {
    "uuid": "1a674452-a6ca-4c57-a5a2-4d30b12cfd55",
    "name": "Fairness Analysis 2",
    "group": "Group A",
    "attributes": [
      "age",
      "sex"
    ],
    "loader_model": {
      "id": "loader_onnx",
      "parameters_value": {}
    },
    "loader_data": {
      "id": "loader_csvdataset",
      "parameters_value": {
        "on_bad_lines": "skip",
        "delimiter": ";"
      }
    },
    "domain": "finance",
    "metrics": [
      {
        "id": "metric_fairdemo",
        "parameters_value": {}
      }
    ],
    "url_data": "http://www.sampleurl.com",
    "url_model": "http://www.samplemodelurl.com"
  },
  "data": {
    "loaders": [
      {
        "id": "loader_csvdataset",
        "name": "CSV Loader (CSVDataset)",
        "description": "Loads a CSV dataset",
        "file_name": "load_data_csv",
        "parameter_info": "on_bad_lines, supported values {‘error’, ‘warn’, ‘skip’} default 'skip'\n delimiter, default ','.\n Please note that the options should be provided in the following form: {\"on_bad_lines\" : \"skip\", \"delimiter\" : \";\"}",
        "parameter_default": {
          "on_bad_lines": "skip",
          "delimiter": ";"
        },
        "component_type": "LOADER_DATA",
        "input_types": [],
        "output_types": [
          "CSVDataset"
        ]
      }
    ],
    "domains": [
      {
        "id": "images",
        "name": "Face recognition",
        "attributes": []
      },
      {
        "id": "finance",
        "name": "Finance",
        "attributes": []
      }
    ]
  }
}
```

GET /wizard/databias/attributes/{uuid}

```json
{
  "data": {
    "attributes": [
      "PAYEXPENSES",
      "LENTAMOUNT",
      "TARGET",
      "PAYAMOUNT",
      "GENDER",
      "LASTPAYAMOUNT",
      "BASE_INTEREST_RATE",
      "CONTRIBUTION_INTEREST_RATE",
      "COLLATERAL_AMOUNT",
      "LENTINITAMOUNT",
      "INTEREST",
      "AGE",
      "PAYINTEREST"
    ],
    "matching_attributes": [
      "GENDER"
    ]
  },
  "is_error": false,
  "result_id": "STATUS_OK",
  "result_message": "OK",
  "selections": {
    "domain": "finance",
    "group": "Finance group",
    "is_error": false,
    "loader_data": {
      "id": "data_auto_csv",
      "parameters_value": {
        "max_discrete": 10,
        "path": "http://kfp-minio.local.exus.ai:8082/public-data/training_1.csv"
      }
    },
    "loader_model": {
      "id": "no_model",
      "parameters_value": {}
    },
    "name": "Finance bias check",
    "result_id": "STATUS_OK",
    "result_message": "OK",
    "run_type": "MODEL_BIAS",
    "step": 3,
    "uuid": "603df697-1c3d-4162-890e-755852911e54"
  }
}
```

GET /wizard/databias/metric/{uuid}

```json
{
  "selections": {
    "uuid": "1a674452-a6ca-4c57-a5a2-4d30b12cfd55",
    "name": "Fairness Analysis 2",
    "group": "Group A",
    "attributes": [
      "age",
      "sex"
    ],
    "loader_model": {
      "id": "loader_onnx",
      "parameters_value": {}
    },
    "loader_data": {
      "id": "loader_csvdataset",
      "parameters_value": {
        "on_bad_lines": "skip",
        "delimiter": ";"
      }
    },
    "domain": "finance",
    "metrics": [
      {
        "id": "metric_fairdemo",
        "parameters_value": {}
      }
    ],
    "url_data": "http://www.sampleurl.com",
    "url_model": "http://www.samplemodelurl.com"
  },
  "data": {
    "metrics": [
      {
        "id": "metric_fairdemo",
        "name": "Fairbench Analysis",
        "description": "Does fairbench analysis on CSVDataset and an ONNX model",
        "file_name": "do_metric_fb",
        "parameter_info": "No parameters needed.",
        "parameter_default": {},
        "component_type": "METRIC",
        "input_types": [
          "CSVDataset",
          "ONNXModel"
        ],
        "output_types": []
      }
    ]
  }
}
```

GET /wizard/databias/overview/{uuid}

```json
{
  "selections": {
    "uuid": "1a674452-a6ca-4c57-a5a2-4d30b12cfd55",
    "name": "Fairness Analysis 2",
    "group": "Group A",
    "attributes": [
      "age",
      "sex"
    ],
    "loader_model": {
      "id": "loader_onnx",
      "parameters_value": {}
    },
    "loader_data": {
      "id": "loader_csvdataset",
      "parameters_value": {
        "on_bad_lines": "skip",
        "delimiter": ";"
      }
    },
    "domain": "finance",
    "metrics": [
      {
        "id": "metric_fairdemo",
        "parameters_value": {}
      }
    ],
    "url_data": "http://www.sampleurl.com",
    "url_model": "http://www.samplemodelurl.com"
  }
}
```

GET /wizard/databias/submit/{uuid}

```json
{
  "selections": {
    "uuid": "1a674452-a6ca-4c57-a5a2-4d30b12cfd58",
    "name": "Fairness Analysis 1",
    "group": "Group B",
    "run_id": "54b68553-6a54-428f-aec0-658d520fa1f2",
    "run_type": "MODEL_BIAS",
    "attributes": [
      "age",
      "sex"
    ],
    "loader_model": {
      "id": "loader_onnx",
      "parameters_value": {}
    },
    "loader_data": {
      "id": "loader_csvdataset",
      "parameters_value": {
        "on_bad_lines": "skip",
        "delimiter": ";"
      }
    },
    "domain": "finance",
    "metrics": [
      {
        "id": "metric_fairdemo",
        "parameters_value": {}
      }
    ],
    "url_data": "http://www.sampleurl.com",
    "url_model": "http://www.samplemodelurl.com"
  }
}
```

GET /wizard/databias/results/{uuid}

```json
{
  "selections": {
    "uuid": "1a674452-a6ca-4c57-a5a2-4d30b12cfd58",
    "name": "Fairness Analysis 1",
    "group": "Group B",
    "run_id": "54b68553-6a54-428f-aec0-658d520fa1f2",
    "run_type": "MODEL_BIAS",
    "attributes": [
      "age",
      "sex"
    ],
    "loader_model": {
      "id": "loader_onnx",
      "parameters_value": {}
    },
    "loader_data": {
      "id": "loader_csvdataset",
      "parameters_value": {
        "on_bad_lines": "skip",
        "delimiter": ";"
      }
    },
    "domain": "finance",
    "metrics": [
      {
        "id": "metric_fairdemo",
        "parameters_value": {}
      }
    ],
    "url_data": "http://www.sampleurl.com",
    "url_model": "http://www.samplemodelurl.com",
    "run_artifacts": [
      "http://kfp.local.exus.ai:8010/artifacts/minio/mlpipeline/v2/artifacts/fairdemo-pipeline-new/0c9df7a2-7dcd-447f-8338-1df289453c27/new-metric/output"
    ]
  }
}
```

GET /wizard/databias/runs

```json
{
    "runs": [
        {
            "group": "Group B",
            "name": "Fairness Analysis 1",
            "run_end_time": "2024-03-29T15:27:17",
            "run_id": "d74494f0-e65e-46e4-b747-0e4622758763",
            "run_start_time": "2024-03-29T15:26:04",
            "run_status": "Succeeded",
            "run_type": "MODEL_BIAS",
            "uuid": "1a674452-a6ca-4c57-a5a2-4d30b12cfd58"
        }
    ]
}
```

### Request examples

POST /wizard/store/{uuid}

Example of the body of the message

```json
 {
    "uuid": "1a674452-a6ca-4c57-a5a2-4d30b12cfd58",
    "name": "Fairness Analysis 1",
    "group": "Group B",
    "attributes": [
      "age",
      "sex"
    ],
    "loader_model": {
      "id": "loader_onnx",
      "parameters_value": {}
    },
    "loader_data": {
      "id": "loader_csvdataset",
      "parameters_value": {
        "on_bad_lines": "skip",
        "delimiter": ";"
      }
    },
    "domain": "finance",
    "metrics": [
      {
        "id": "metric_fairdemo",
        "parameters_value": {}
      }
    ],
    "url_data": "http://www.sampleurl.com",
    "url_model": "http://www.samplemodelurl.com"
  }
```

POST /wizard/users/add

Example body of the message

```json
{
    "email": "datam@example.com",
    "username": "datam",
    "enabled": true,
    "firstName": "FirstData",
    "lastName": "LastData",
    "password": "data"
}
```

Response example

```json
{
    "is_error": false,
    "result_id": "STATUS_OK",
    "result_message": "OK"
}
```

POST /wizard/import/component

Example body of the message

```json
{
  "yaml_file_url": "https://raw.githubusercontent.com/mammoth-eu/mammoth-commons/refs/heads/dev/component_metadata/data_graph.yaml",
  "meta_yaml_file_url": "https://raw.githubusercontent.com/mammoth-eu/mammoth-commons/refs/heads/dev/catalogue/dataset_loaders/component_metadata/data_graph_meta.yaml"
}
```

Response example

```json
{
    "is_error": false,
    "result_id": "STATUS_OK",
    "result_message": "OK"
}
```

GET /wizard/users/get

Response example

```json
{
  "is_error": false,
  "result_id": "STATUS_OK",
  "result_message": "OK",
  "users": [
    {
      "email": "user@user.com",
      "user_id": "bf39a54e-d0ac-4ffa-8703-5922df790a7e",
      "username": "user"
    },
    {
      "email": "user1@user.com",
      "user_id": "7575970b-147c-46f9-9c7a-1f5228bfbada",
      "username": "user1"
    }
  ]
}
```

GET /wizard/users/delete/{user_id}

Response example

```json
{
    "is_error": false,
    "result_id": "STATUS_OK",
    "result_message": "OK"
}
```

GET /wizard/databias/resultlinks/{uuid}

Response example

```json
{
  "result_id": "STATUS_OK",
  "result_message": "OK",
  "is_error": false,
  "selections": {
    "result_id": "STATUS_OK",
    "result_message": "OK",
    "is_error": false,
    "uuid": "ce8ef1aa-fd53-4716-b8f7-d2b261ceff3a",
    "name": "resultrun",
    "group": "resultgroup",
    "run_status": "Succeeded",
    "run_id": "d4762ccf-2195-48b0-9506-239e080a3e69",
    "run_type": "MODEL_BIAS",
    "run_start_time": "2025-05-20T09:30:16",
    "run_end_time": "2025-05-20T09:33:41",
    "attributes": [
      "AGE",
      "GENDER"
    ],
    "loader_model": {
      "id": "no_model",
      "parameters_value": {}
    },
    "loader_data": {
      "id": "data_auto_csv",
      "parameters_value": {
        "max_discrete": 10,
        "path": "http://minio-service:9000/public-data/training_1.csv"
      }
    },
    "domain": "finance",
    "metrics": [
      {
        "id": "sklearn_audit",
        "parameters_value": {
          "compare_groups": "Pairwise",
          "intersectional": true,
          "predictor": "Logistic regression",
          "problematic_deviation": 0.1,
          "show_non_problematic": false,
          "top_recommendations": 3
        }
      }
    ],
    "run_artifacts": [
      "minio-service:9000/public-data/training_1.csv",
      "http://kfp.local.exus.ai:8082/artifacts/minio/mlpipeline/v2/artifacts/resultrun/d4762ccf-2195-48b0-9506-239e080a3e69/no-model/output",
      "http://kfp.local.exus.ai:8082/artifacts/minio/mlpipeline/v2/artifacts/resultrun/d4762ccf-2195-48b0-9506-239e080a3e69/data-auto-csv/output",
      "http://kfp.local.exus.ai:8082/artifacts/minio/mlpipeline/v2/artifacts/resultrun/d4762ccf-2195-48b0-9506-239e080a3e69/sklearn-audit/output"
    ],
    "result_links": [
      {
        "name": "no-model",
        "url": "http://kfp.local.exus.ai:8082/artifacts/minio/mlpipeline/v2/artifacts/resultrun/d4762ccf-2195-48b0-9506-239e080a3e69/no-model/output",
        "type": "artifact"
      },
      {
        "name": "sklearn-audit",
        "url": "http://kfp.local.exus.ai:8082/artifacts/minio/mlpipeline/v2/artifacts/resultrun/d4762ccf-2195-48b0-9506-239e080a3e69/sklearn-audit/output",
        "type": "artifact"
      },
      {
        "name": "data-auto-csv",
        "url": "http://kfp.local.exus.ai:8082/artifacts/minio/mlpipeline/v2/artifacts/resultrun/d4762ccf-2195-48b0-9506-239e080a3e69/data-auto-csv/output",
        "type": "artifact"
      },
      {
        "name": "no-model-driver",
        "url": "http://kfp.local.exus.ai:8082/k8s/pod/logs?podname=resultrun-zrndk-system-container-driver-2093764909&podnamespace=kubeflow&runid=d4762ccf-2195-48b0-9506-239e080a3e69",
        "type": "log"
      },
      {
        "name": "executor",
        "url": "http://kfp.local.exus.ai:8082/k8s/pod/logs?podname=resultrun-zrndk-system-container-impl-2520830774&podnamespace=kubeflow&runid=d4762ccf-2195-48b0-9506-239e080a3e69",
        "type": "log"
      },
      {
        "name": "sklearn-audit-driver",
        "url": "http://kfp.local.exus.ai:8082/k8s/pod/logs?podname=resultrun-zrndk-system-container-driver-3168885040&podnamespace=kubeflow&runid=d4762ccf-2195-48b0-9506-239e080a3e69",
        "type": "log"
      },
      {
        "name": "executor",
        "url": "http://kfp.local.exus.ai:8082/k8s/pod/logs?podname=resultrun-zrndk-system-container-impl-332356295&podnamespace=kubeflow&runid=d4762ccf-2195-48b0-9506-239e080a3e69",
        "type": "log"
      },
      {
        "name": "executor",
        "url": "http://kfp.local.exus.ai:8082/k8s/pod/logs?podname=resultrun-zrndk-system-container-impl-3501159803&podnamespace=kubeflow&runid=d4762ccf-2195-48b0-9506-239e080a3e69",
        "type": "log"
      },
      {
        "name": "root-driver",
        "url": "http://kfp.local.exus.ai:8082/k8s/pod/logs?podname=resultrun-zrndk-system-dag-driver-3708478916&podnamespace=kubeflow&runid=d4762ccf-2195-48b0-9506-239e080a3e69",
        "type": "log"
      },
      {
        "name": "data-auto-csv-driver",
        "url": "http://kfp.local.exus.ai:8082/k8s/pod/logs?podname=resultrun-zrndk-system-container-driver-4185585161&podnamespace=kubeflow&runid=d4762ccf-2195-48b0-9506-239e080a3e69",
        "type": "log"
      }
    ],
    "step": 5
  }
}
```

GET /wizard/databias/status/{uuid}

Response example

A string containing ready to render HTML code that displayes the status of the pipeline run
