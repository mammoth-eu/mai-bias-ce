# from keycloak import KeycloakAdmin
# from keycloak import KeycloakOpenIDConnection
#
# keycloak_connection = KeycloakOpenIDConnection(
#     server_url="http://keycloak.local.exus.ai:8080/",
#     username="kc_admin",
#     password="kc_admin_pass",
#     realm_name="master",
#     client_id="toolkit-api",
#     client_secret_key="PUmxr7V4itOsTyzCKE0Bvrxe6btpxtG7",
#     verify=False,
# )
# keycloak_admin = KeycloakAdmin(connection=keycloak_connection)
#
#
# print(keycloak_admin.users_count())






from keycloak import KeycloakAdmin

keycloak_admin = KeycloakAdmin(
    server_url="http://keycloak.local.exus.ai:8080/",
    username='kc_admin',
    password='kc_admin_pass',
    realm_name="toolkit",
    user_realm_name="master")

print(keycloak_admin)

count_users = keycloak_admin.users_count()

print(count_users)

new_user = keycloak_admin.create_user({"email": "example@example.com",
                                       "username": "example@example.com",
                                       "enabled": True,
                                       "firstName": "Example",
                                       "lastName": "Example",
                                       "credentials": [{"value": "secret","type": "password",}]})

count_users = keycloak_admin.users_count()

print(count_users)