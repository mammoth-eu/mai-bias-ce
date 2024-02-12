# API Endpoints

Here you can find documentation regarding the API endpoints used mostly for UI
interface, front end website.

## Wizard endpoints

- GET /wizard/databias/model/{uuid}
- GET /wizard/databias/data/{uuid}
- GET /wizard/databias/attributes/{uuid}
- GET /wizard/databias/metric/{uuid}
- GET /wizard/databias/overview/{uuid}

First version sample json message

```json
{
  "selections": {
    "uuid": "13dbdd16-c5c5-4e93-87af-028289734d73",
    "name": "Fairness Analysis",
    "group": "Group A",
    "url_data": "http://www.sampleurl.com",
    "url_model": "http://www.samplemodelurl.com",
    "attributes": [
      "age",
      "gender"
    ],
    "data_loader": {
      "id": "csv",
      "parameters_value": "{\"on_bad_lines\" : \"skip\", \"delimiter\" : \";\"}"
    },
    "model_loader": {
      "id": "onnx",
      "parameters_value": ""
    },
    "domain": "finance",
    "metrics": [
      {
        "id": "simple",
        "parameters_value": ""
      }
    ]
  },
  "data": {
    "attributes": [
      "age",
      "gender",
      "race",
      "religion"
    ],
    "loaders": [
      {
        "id": "csv",
        "name": "CSV Loader",
        "description": "Loads a CSV dataset",
        "parameter_info": "on_bad_lines, supported values {‘error’, ‘warn’, ‘skip’} default 'skip'\n delimiter, default ','.\n Please note that the options should be provided in the following form: {\"on_bad_lines\" : \"skip\", \"delimiter\" : \";\"}",
        "parameter_default": "{\"on_bad_lines\" : \"skip\", \"delimiter\" : \";\"}"
      }
    ],
    "domains": [
      {
        "id": "financial",
        "name": "Financial"
      }
    ],
    "metrics": [
      {
        "id": "simple",
        "name": "Simple Metric",
        "description": "A metric that does simple bias analysis",
        "parameter_info": "No parameters",
        "parameter_default": "{}"
      }
    ]
  }
}
```

Actual response from API endpoint:

Please note that in the available loaders section the proper loaders will be included per wizard page. Data for dataset
step and model for model step.

```json
{
  "selections": {
    "uuid": "543256435243-53425435-423534",
    "name": "Fairness Analysis",
    "group": "Group A",
    "attributes": [
      "age",
      "sex"
    ],
    "ai_model_loader": {
      "id": "onnx",
      "parameters_value": {
        "on_bad_lines": "skip",
        "delimiter": ";"
      }
    },
    "data_loader": {
      "id": "csv",
      "parameters_value": {}
    },
    "domain": "finance",
    "metrics": [
      {
        "id": "simple",
        "parameters_value": {}
      }
    ],
    "url_data": "http://www.sampleurl.com",
    "url_model": "http://www.samplemodelurl.com"
  },
  "data": {
    "attributes": [
      "age",
      "sex",
      "race"
    ],
    "loaders": [
      {
        "id": "csv",
        "name": "CSV Loader",
        "description": "CSV data loader",
        "parameter_info": "None",
        "parameter_default": {}
      },
      {
        "id": "onnx",
        "name": "ONNX Loader",
        "description": "ONNX model loader",
        "parameter_info": "None",
        "parameter_default": {}
      }
    ],
    "domains": [
      {
        "id": "financial",
        "name": "Financial"
      }
    ],
    "metrics": [
      {
        "id": "simple",
        "name": "Simple Metric",
        "description": "Simple Bias metric",
        "parameter_info": "None",
        "parameter_default": {}
      }
    ]
  }
}

```


Next version sample Json Message (heavy draft)

```json
{
  "selections": {
    "uuid": "13dbdd16-c5c5-4e93-87af-028289734d73",
    "name": "Fairness Analysis",
    "group": "Group A",
    "data_loader": {
      "id": "csv",
      "parameters": [
        {
          "name": "on_bad_lines",
          "value": "skip"
        }
      ]
    },
    "model_loader": {
      "name": "onnx",
      "parameters": []
    },
    "domain": "finance",
    "metrics": [
      "simple"
    ],
    "url_data": "http://www.sampleurl.com",
    "url_model": "http://www.samplemodelurl.com"
  },
  "data": {
    "loaders": [
      {
        "id": "csv",
        "name": "CSV Loader",
        "parameters": [
          {
            "name": "on_bad_lines",
            "value": [
              "skip",
              "stop"
            ]
          },
          {
            "name": "delimiter",
            "value": []
          }
        ]
      }
    ],
    "domains": [
      {
        "id": "financial",
        "name": "Financial"
      }
    ],
    "metrics": [
      {
        "id": "simple",
        "name": "Simple Metric"
      }
    ]
  }
}
```
