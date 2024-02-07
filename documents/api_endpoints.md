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
      "simple"
    ],
    "metrics_parameters_value": []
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
        "name": "Simple Metric"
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
