from src.models import ApiResult, ResultIds

from .config.config import (
    KEYCLOAK_SERVER_URL,
    KEYCLOAK_USERNAME,
    KEYCLOAK_PASSWORD,
    KEYCLOAK_REALM_NAME,
    KEYCLOAK_USER_REALM,
)
from src.models import UserInfo
from keycloak import KeycloakAdmin, KeycloakDeleteError

from .models import UserList, UserInfoResult


def __connect_to_keycloak__() -> KeycloakAdmin:
    return KeycloakAdmin(
        server_url=KEYCLOAK_SERVER_URL,
        username=KEYCLOAK_USERNAME,
        password=KEYCLOAK_PASSWORD,
        realm_name=KEYCLOAK_REALM_NAME,
        user_realm_name=KEYCLOAK_USER_REALM,
    )


def is_first_run() -> bool:
    keycloak_admin = __connect_to_keycloak__()
    return keycloak_admin.users_count() == 0


def create_user(user_info: UserInfo) -> ApiResult:
    try:
        keycloak_admin = __connect_to_keycloak__()
        keycloak_admin.create_user(
            {
                "email": user_info.email,
                "username": user_info.username,
                "enabled": True,
                "firstName": user_info.firstname,
                "lastName": user_info.lastname,
                "credentials": [
                    {
                        "value": user_info.password,
                        "type": "password",
                    }
                ],
            }
        )
    except Exception as err:
        print(f"An unexpected error occurred: {err}")
        return ApiResult(
            is_error=True,
            result_message=f"An unexpected error occurred: {err}",
            result_id=ResultIds.STATUS_ERROR.value,
        )
    return ApiResult()


def get_kc_users() -> UserList:
    try:
        keycloak_admin = __connect_to_keycloak__()
        users = keycloak_admin.get_users({})
        users_list = UserList()
        users_list.users = []
        for user in users:
            user_info_result = UserInfoResult(
                user_id=user["id"],
                username=user["username"],
                email=user["email"],
            )
            users_list.users.append(user_info_result)
    except Exception as err:
        print(f"An unexpected error occurred: {err}")
        return UserList(
            is_error=True,
            result_message=f"An unexpected error occurred: {err}",
            result_id=ResultIds.STATUS_ERROR.value,
        )
    return users_list


def delete_kc_user(keycloak_user_id: str) -> ApiResult:
    try:
        keycloak_admin = __connect_to_keycloak__()
        keycloak_admin.delete_user(user_id=keycloak_user_id)
    except KeycloakDeleteError as err:
        return ApiResult(
            is_error=True,
            result_message=f"An unexpected error occurred: {err}",
            result_id=ResultIds.STATUS_ERROR.value,
            status_code=err.response_code,
        )
    except Exception as err:
        print(f"An unexpected error occurred: {err}")
        return ApiResult(
            is_error=True,
            result_message=f"An unexpected error occurred: {err}",
            result_id=ResultIds.STATUS_ERROR.value,
            status_code=502,
        )
    return ApiResult()


def handle_default_user() -> bool:
    keycloak_admin = __connect_to_keycloak__()
    print("Checking for default toolkit user")
    if keycloak_admin.users_count() == 0:
        print("There are no active users")
        user_info = UserInfo(
            username="admin",
            password="admin",
            email="admin@admin.admin"
        )
        try:
            print("Creating default toolkit user")
            keycloak_admin.create_user(
                {
                    "email": user_info.email,
                    "username": user_info.username,
                    "enabled": True,
                    "firstName": user_info.firstname,
                    "lastName": user_info.lastname,
                    "credentials": [
                        {
                            "value": user_info.password,
                            "type": "password",
                        }
                    ],
                }
            )
            return True
        except Exception as err:
            print(f"Cannot create default initial admin user: {err}")
            return False
    else:
        print("Users exist")
        return True

