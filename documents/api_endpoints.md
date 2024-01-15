# API Endpoints

Here you can find documentation regarding the API endpoints used mostly for UI
interface, front end website.

## Wizard endpoints

### GET /wizard/databias/data/{rsid}

Sample Json Message

```json
{
  "selections": {
    "uuid": "13dbdd16-c5c5-4e93-87af-028289734d73",
    "name": "John",
    "group": "Group A",
    "loader": "csv",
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
        "value": "CSV Loader"
      }
    ],
    "domains": [
      {
        "id": "financial",
        "value": "Financial"
      }
    ],
    "metrics": [
      {
        "id": "simple",
        "value": "Simple Metric"
      }
    ]
  }
}
```
