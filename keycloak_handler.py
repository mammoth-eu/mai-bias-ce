from flask import Flask, jsonify, request
from flasgger import Swagger, swag_from
from flask_cors import CORS
import random
import string
from typing import Any

from keycloak import (
    KeycloakAdmin,
    KeycloakOpenIDConnection,
    KeycloakPostError,
    KeycloakOpenID,
)

keycloak_connection = KeycloakOpenIDConnection(
    server_url=KEYCLOAK_SERVER_URL,
    username=KEYCLOAK_ADMIN_USER,
    password=KEYCLOAK_ADMIN_PASSWORD,
    realm_name="relevium",
    client_id=KEYCLOAK_CLIENT_ID,
    client_secret_key=KEYCLOAK_CLIENT_PASSWORD,
    verify=False,
)
keycloack_admin = KeycloakAdmin(connection=keycloak_connection)


@app.route("/patient/activation_code", methods=["GET"])
@swag_from("swagger_yml/get_activation_code.yml", filetype="yml")
def get_activation_code():
    """
    This route allow Carl Web App to retreive an activation code for a patient.
    The activation code will be used instead of username and password to autheticate front end apps to back end services.
    Here are all the steps followed by this route:
    1. Retreive, if present and not activated, the patient from MongoDB using the patient_id param
    2. Create credetials and register the patient to keycloak
    3. Generate an activation code that follow this pattern patient_id@<6 digit>
    4. Add keycloak credentials and activation code to the MongoDB collection
    5. Send back the activation code
    """
    # TODO: generate and save the QR code from the activation code (pending response)


    if not __register_to_keycloak__(username=user, password=password):
        log.error("internal error in registering the new patient on keycloak")
        return jsonify(
            {"error": "internal error in registering the new patient on keycloak"}, 500
        )
    log.info("patient registered on keycloak")

    activation_code = __generate_activation_code__(username=patient_id)
    if __store_keycloak_credentials__(
            collection=collection,
            patient=patient_result,
            password=password,
            username=user,
            activation_code=activation_code,
    ):
        log.info("sending back activation code")
        return jsonify({"activation_code": activation_code}, 200)
    else:
        return jsonify({"error": "can't update the patient on database."}, 500)


def __store_keycloak_credentials__(
        collection: Collection,
        patient: Any,
        password: str,
        username: str,
        activation_code: str,
) -> bool:
    patient["keycloak_username"] = username
    patient["keycloak_password"] = password
    patient["activation_code"] = activation_code
    result = collection.update_one(
        {"patient_id": patient["patient_id"]}, {"$set": patient}
    )
    if result:
        log.info("Patient info updated on database")
        return True
    else:
        log.error(
            f"Unexpected: it was impossible to update with the following patient:\n{patient}"
        )
        return False


def __is_valid_patient__(patient: Any) -> bool:
    if not patient:
        log.error(f"id provided does not exist in db")
        return False
    if patient["activated"]:
        log.error("id provided is of an already active patient")
        return False
    log.debug(
        f"Number of patient retreived is expected to be 1, received: {len(patient['patient_id'])}"
    )

    log.info("patient found on database and is not activated")
    return True


def __register_to_keycloak__(username: str, password: str) -> bool:
    try:
        new_patient_user = keycloack_admin.create_user(
            {
                "username": username,
                "enabled": True,
                "credentials": [
                    {
                        "value": password,
                        "type": "password",
                    }
                ],
            },
            exist_ok=True,
        )
    except (
            KeycloakPostError
    ) as e:  # this try catch can be removed putting existin_ok=True. This behavior has to be discussed
        log.error(f"The user {username} already exist.\n{e}")
        return False
    log.debug(f"Keycloak user representation: {new_patient_user}")
    return True


def __reterieve_token__(patient: dict) -> dict:
    log.info("Connecting to keycloak with the patient credentials")
    log.debug(
        f"Patient Keycloak User: {patient['keycloak_username']}\nPatient Keycloak Password: {patient['keycloak_password']}"
    )
    keycloak_connection = KeycloakOpenID(
        server_url=KEYCLOAK_SERVER_URL,
        # username=patient["keycloak_username"],
        # password=patient["keycloak_password"],
        realm_name="relevium",
        client_id=KEYCLOAK_CLIENT_ID,
        client_secret_key=KEYCLOAK_CLIENT_PASSWORD,
        # verify=False,
    )
    log.info("Retrieving token")
    access_token = keycloak_connection.token(
        patient["keycloak_username"], patient["keycloak_password"]
    )["access_token"]
    log.debug(f"Token retreived: {access_token}")
    if access_token:
        return access_token
    else:
        log.error("Cannot connect to keycloak with the current credentials.")
        log.debug(
            f"username:{patient['keycloak_username']}\npassword:{patient['keycloak_password']}"
        )
        return None



def __validate__(token: str):
    import requests
    from jose import jwt

    public_key_url = (
        # "https://relevium-dev.hua.gr/auth/realms/relevium/protocol/openid-connect/certs"
            KEYCLOAK_SERVER_URL
            + "realms/relevium/protocol/openid-connect/certs"
    )
    public_key = requests.get(public_key_url).json()["keys"][1]

    rsa_key = {
        "kty": public_key["kty"],
        "kid": public_key["kid"],
        "use": public_key["use"],
        "n": public_key["n"],
        "e": public_key["e"],
    }

    try:
        payload = jwt.decode(
            token, rsa_key, algorithms=["RS256"], options={"verify_at_hash": False}
        )
        log.info("Token verified")
        log.debug(f"Token verified: {payload}")
        return payload
    except Exception as e:
        log.info("Token verification failed")
        return None


if __name__ == "__main__":
    app.run(debug=True)
