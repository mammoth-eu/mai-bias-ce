import requests
import json

# Set up Keycloak details
KEYCLOAK_URL = "http://localhost:8080"  # Your Keycloak URL
REALM = "master"  # Your Realm
ADMIN_USERNAME = "admin"  # Keycloak admin username
ADMIN_PASSWORD = "admin"  # Keycloak admin password
CLIENT_ID = "admin-cli"  # Client ID for admin

# Step 1: Get an admin access token from Keycloak
def get_admin_token():
    token_url = f"{KEYCLOAK_URL}/realms/{REALM}/protocol/openid-connect/token"
    data = {
        'grant_type': 'password',
        'client_id': CLIENT_ID,
        'username': ADMIN_USERNAME,
        'password': ADMIN_PASSWORD
    }
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded'
    }

    response = requests.post(token_url, data=data, headers=headers)

    if response.status_code == 200:
        return response.json().get('access_token')
    else:
        raise Exception(f"Failed to get access token: {response.text}")

# Step 2: Create a new user
def create_user(access_token, username, first_name, last_name, email):
    url = f"{KEYCLOAK_URL}/admin/realms/{REALM}/users"
    headers = {
        'Authorization': f"Bearer {access_token}",
        'Content-Type': 'application/json'
    }
    payload = {
        "username": username,
        "firstName": first_name,
        "lastName": last_name,
        "email": email,
        "enabled": True
    }

    response = requests.post(url, data=json.dumps(payload), headers=headers)

    if response.status_code == 201:
        print("User created successfully!")
    else:
        raise Exception(f"Failed to create user: {response.text}")

# Step 3: Set password for the newly created user
def set_user_password(access_token, user_id, password):
    url = f"{KEYCLOAK_URL}/admin/realms/{REALM}/users/{user_id}/reset-password"
    headers = {
        'Authorization': f"Bearer {access_token}",
        'Content-Type': 'application/json'
    }
    payload = {
        "type": "password",
        "value": password,
        "temporary": False  # False means this is a permanent password
    }

    response = requests.put(url, data=json.dumps(payload), headers=headers)

    if response.status_code == 204:
        print("Password set successfully!")
    else:
        raise Exception(f"Failed to set password: {response.text}")

# Step 4: Get the user ID by username
def get_user_id(access_token, username):
    url = f"{KEYCLOAK_URL}/admin/realms/{REALM}/users"
    headers = {
        'Authorization': f"Bearer {access_token}"
    }
    params = {
        "username": username
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200 and len(response.json()) > 0:
        return response.json()[0]['id']
    else:
        raise Exception(f"Failed to fetch user ID for {username}: {response.text}")

# Main execution
if __name__ == "__main__":
    try:
        # Replace with the user details you want to create
        username = "newuser"
        first_name = "New"
        last_name = "User"
        email = "newuser@example.com"
        password = "securepassword"

        # Step 1: Get admin access token
        admin_token = get_admin_token()

        # Step 2: Create the user
        create_user(admin_token, username, first_name, last_name, email)

        # Step 3: Get the created user's ID
        user_id = get_user_id(admin_token, username)

        # Step 4: Set the password for the user
        set_user_password(admin_token, user_id, password)

        print(f"User {username} created and password set successfully.")

    except Exception as e:
        print(f"An error occurred: {e}")
