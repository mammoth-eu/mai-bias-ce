# Internal database of configuration engine module

## Info

Internal database is needed to store the users selections and inputs from the
wizard screens. At the end of the wizard based on the selections stored on the
database, which in the realirty is the configuration needed to setup the
pipeline, the pipeline is created and given to kfp for execution.

## Database structure

```mermaid
erDiagram
    USER {
        string name PK
    }

    CONFIGURATION {
        string uuid PK "UUID"
        string name
        string group
        string dataLoaderId "Selected data loader"
        string modelLoaderId "Selected model loader"
        string domainId "Selected domain"
        string[] metricId "Selected metrics"
        string dataUri "Datasource URL"
        string modelUri "Model URL"
        string protectedAttributes "List with attributes"
        string runParameters "Key/Value list per component"

    }

    COMPONENT_TYPE {
        string type PK "loader_data/loader_model/bias"
    }

    COMPONENT {
        string id PK
        string name
        string description
        string parameterInfo
        string type
        string inputType
        string outputType
    }

    INPUT_OUTPUT_TYPE {
        string id PK
    }

    DOMAIN {
        string id PK
        string name
    }

    USER ||--o{ CONFIGURATION : has
    CONFIGURATION }|..|{ COMPONENT : has
    CONFIGURATION }|--|| DOMAIN : has
    COMPONENT }o--|| COMPONENT_TYPE : has
    COMPONENT ||--o{ INPUT_OUTPUT_TYPE : has
```
