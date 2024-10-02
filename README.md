# MAMMOth Configuration Engine Module

## About

This repository contains the core code for MAMMOth configuration engine module.

We may restructure it as we proceed.

Currently includes API, Keycloak and Krakend in the same repo.

Please check documents folder for further documentation.

After cloning the repo locally run it with the following command:

```bash
docker compose up --build
```

Please always run even the modules through docker as this is the way to pass
environment variables to all the parts of the application.

Example

```bash
docker compose up api-db api --build
```

## Useful links

- API Endpoint (Krakend):
  [http://krakend.local.exus.ai:8081](http://krakend.local.exus.ai:8081)
- Keycloak:
  [http://keycloak.local.exus.ai:8080](http://keycloak.local.exus.ai:8080)
- API Documentation:[http://localhost:8080/docs](http://localhost:8080/docs)
- Mammoth Github: [https://github.com/mammoth-eu](https://github.com/mammoth-eu)
- Mammoth Commons Library:
  [https://github.com/mammoth-eu/mammoth-commons](https://github.com/mammoth-eu/mammoth-commons)
- Mammoth toolkit releases:
  [https://github.com/mammoth-eu/mammoth-toolkit-releases](https://github.com/mammoth-eu/mammoth-toolkit-releases)
