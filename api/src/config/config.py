import os
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

API_POSTGRES_USER: str = os.getenv("API_POSTGRES_USER")
API_POSTGRES_PASSWORD: str = os.getenv("API_POSTGRES_PASSWORD")
API_POSTGRES_DATABASE: str = os.getenv("API_POSTGRES_DATABASE")
API_POSTGRES_HOST: str = os.getenv("API_POSTGRES_HOST")
API_POSTGRES_PORT: str = os.getenv("API_POSTGRES_PORT")

KEYCLOAK_SERVER_URL: str = os.getenv("API_KEYCLOAK_SERVER_URL")
KEYCLOAK_USERNAME: str = os.getenv("API_KEYCLOAK_USERNAME")
KEYCLOAK_PASSWORD: str = os.getenv("API_KEYCLOAK_PASSWORD")
KEYCLOAK_REALM_NAME: str = os.getenv("API_KEYCLOAK_REALM_NAME")
KEYCLOAK_USER_REALM: str = os.getenv("API_KEYCLOAK_USER_REALM")

CONNECTION = os.getenv("DB_CONNECTION")

KFP_V1_API_RUN = os.getenv("KFP_RUNS_API_V1")
KFP_INSTANCE = os.getenv("KFP_INSTANCE")
KFP_FILE_SERVER_HOST = os.getenv("KFP_FILE_SERVER_HOST")
