import requests

BASE_URL = "http://127.0.0.1:8001/api/medicines/"
AUTH = ("colleague", "colleague123")  # логін/пароль з проекту колеги


def get_list():
    r = requests.get(BASE_URL, auth=AUTH)
    print("LIST:", r.status_code, r.json())


def create_item():
    data = {
        "name": "FromRequests",
        "type": "testType",
        "price": "123.45",
    }
    r = requests.post(BASE_URL, json=data, auth=AUTH)
    print("CREATE:", r.status_code, r.json())
    return r.json().get("medicine_id")


def get_item(pk: int):
    r = requests.get(f"{BASE_URL}{pk}/", auth=AUTH)
    print("GET:", r.status_code, r.json())


def update_item(pk: int):
    data = {
        "name": "UpdatedFromRequests",
        "type": "updatedType",
        "price": "222.22",
    }
    r = requests.put(f"{BASE_URL}{pk}/", json=data, auth=AUTH)
    print("UPDATE:", r.status_code, r.json())


def delete_item(pk: int):
    r = requests.delete(f"{BASE_URL}{pk}/", auth=AUTH)
    print("DELETE:", r.status_code)


if __name__ == "__main__":
    get_list()
    new_id = create_item()
    get_item(new_id)
    update_item(new_id)
    delete_item(new_id)
    get_list()