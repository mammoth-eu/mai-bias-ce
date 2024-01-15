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
        string loaderId "Selected loader"
        string domainId "Selected domain"
        string[] metricId "Selected metrics"
        string dataUri "Datasource URL"
        string modelUri "Model URL"
        string protectedAttributes "List with attributes"
        string runParameters "Key/Value list per component"

    }

    COMPONENTTYPE {
        string type PK "loader/bias"
    }

    COMPONENT {
        string id PK
        string type
        string label
    }

    DOMAIN {
        string id PK
        string label
    }

    USER ||--o{ CONFIGURATION : has
    CONFIGURATION }|..|{ COMPONENT : has
    CONFIGURATION }|--|| DOMAIN : has
    COMPONENT }o--|| COMPONENTTYPE : has
```
