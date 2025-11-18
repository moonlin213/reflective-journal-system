from fastapi.testclient import TestClient

from .main import app
import random

client = TestClient(app)

password = 'Password@123'
name = 'user'

def test_register():
    
    email = f'email@email{random.randint(1, 100000)}.com'
    # Valid register
    response = client.post(
    '/auth/register',
    json={
        "email": email,
        "display_name": name,
        "password": password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })
    print(response.text)
    assert response.status_code == 201
    
def test_register_fail():
    # Valid register
    email = f'email@email{random.randint(1, 100000)}.com'
    response = client.post(
    '/auth/register',
    json={
        "email": email + ".com",
        "display_name": name,
        "password": password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })
    assert response.status_code == 201
    
    # Use the same email
    response = client.post(
    '/auth/register',
    json={
        "email": email + ".com",
        "display_name": name,
        "password": password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })
    assert response.status_code == 400

def test_login():
    # Valid register
    email = f'email@email{random.randint(1, 100000)}.com'
    response = client.post(
    '/auth/register',
    json={
        "email": email,
        "display_name": name,
        "password": password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })
    assert response.status_code == 201
    
    # Try to login
    response = client.post(
    '/auth/login',
    data={
        "username": email,
        "password": password,
    })
    assert response.status_code == 200
    
def test_login_fail():
    # Valid register
    email = f'email@email{random.randint(1, 100000)}.com'
    response = client.post(
    '/auth/register',
    json={
        "email": email,
        "display_name": name,
        "password": password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })
    assert response.status_code == 201
    
    # Try to login
    response = client.post(
    '/auth/login',
    data={
        "username": email,
        "password": "password",
    })
    assert response.status_code == 401
    
def test_login_fail_email_invalid():
    # Valid register
    email = f'email@email{random.randint(1, 100000)}.com'
    response = client.post(
    '/auth/register',
    json={
        "email": email,
        "display_name": name,
        "password": password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })
    assert response.status_code == 201
    
    # Try to login
    response = client.post(
    '/auth/login',
    data={
        "username": email + "email",
        "password": password,
    })
    assert response.status_code == 401

def test_create_journal():
    # Valid register
    email = f'email@email{random.randint(1, 100000)}.com'
    response = client.post(
    '/auth/register',
    json={
        "email": email,
        "display_name": name,
        "password": password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })
    assert response.status_code == 201
    
    # Try to login
    response = client.post(
    '/auth/login',
    data={
        "username": email,
        "password": password,
    })
    assert response.status_code == 200
    
    journal = {
        "course_code": "OPTM8512/21",
        "case": {
            "summary": "Test"
        },
        "self_eval": {
            "good": "qwq",
            "improve": "awa",
        },
        "extras": {
            "cl_type_other_text": ""
        }
    }
    
    create_journal_res = client.post(
    '/journals/',
    json=journal,
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    
    assert create_journal_res.status_code == 201
    
def test_create_journal_failed():
    # Valid register
    email = f'email@email{random.randint(1, 100000)}.com'
    response = client.post(
    '/auth/register',
    json={
        "email": email,
        "display_name": name,
        "password": password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })
    assert response.status_code == 201
    
    # Try to login
    response = client.post(
    '/auth/login',
    data={
        "username": email,
        "password": password,
    })
    assert response.status_code == 200
    
    journal = {
        "course_code": "OPTM8512/21",
        "case": {
            "summary": "Test"
        },
        "self_eval": {
            "good": "qwq",
            "improve": "awa",
        },
        "extras": {
            "cl_type_other_text": ""
        }
    }
    # Use invalid token
    create_journal_res = client.post(
    '/journals/',
    json=journal,
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer adad{response.json()["access_token"]}'
    })
    
    assert create_journal_res.status_code == 403
    
def test_list_journal():
    # Valid register
    email = f'email@email{random.randint(1, 100000)}.com'
    response = client.post(
    '/auth/register',
    json={
        "email": email,
        "display_name": name,
        "password": password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })
    assert response.status_code == 201
    
    # Try to login
    response = client.post(
    '/auth/login',
    data={
        "username": email,
        "password": password,
    })
    assert response.status_code == 200
    
    journal = {
        "course_code": "OPTM8512/21",
        "case": {
            "summary": "Test"
        },
        "self_eval": {
            "good": "qwq",
            "improve": "awa",
        },
        "extras": {
            "cl_type_other_text": ""
        }
    }
    # Use valid token
    create_journal_res = client.post(
    '/journals/',
    json=journal,
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    
    assert create_journal_res.status_code == 201
    
    create_journal_res = client.get(
    '/journals/',
    headers={
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    assert create_journal_res.status_code == 200
    
def test_list_journal_invalid_token():
    # Valid register
    email = f'email@email{random.randint(1, 100000)}.com'
    response = client.post(
    '/auth/register',
    json={
        "email": email,
        "display_name": name,
        "password": password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })
    assert response.status_code == 201
    
    # Try to login
    response = client.post(
    '/auth/login',
    data={
        "username": email,
        "password": password,
    })
    assert response.status_code == 200
    
    journal = {
        "course_code": "OPTM8512/21",
        "case": {
            "summary": "Test"
        },
        "self_eval": {
            "good": "qwq",
            "improve": "awa",
        },
        "extras": {
            "cl_type_other_text": ""
        }
    }
    # Use valid token
    create_journal_res = client.post(
    '/journals/',
    json=journal,
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    
    assert create_journal_res.status_code == 201
    
    create_journal_res = client.get(
    '/journals/',
    headers={
        'Authorization': f'Bearer asdf{response.json()["access_token"]}'
    })
    assert create_journal_res.status_code == 403
    
def test_list_journal_with_search():
    # Valid register
    email = f'email@email{random.randint(1, 100000)}.com'
    response = client.post(
    '/auth/register',
    json={
        "email": email,
        "display_name": name,
        "password": password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })
    assert response.status_code == 201
    
    # Try to login
    response = client.post(
    '/auth/login',
    data={
        "username": email,
        "password": password,
    })
    assert response.status_code == 200
    
    journal = {
        "course_code": "OPTM8512/21",
        "case": {
            "summary": "Test"
        },
        "self_eval": {
            "good": "qwq",
            "improve": "awa",
        },
        "extras": {
            "cl_type_other_text": ""
        }
    }
    # Use valid token
    create_journal_res = client.post(
    '/journals/',
    json=journal,
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    
    assert create_journal_res.status_code == 201
    
    create_journal_res = client.get(
    '/journals?course_code=123',
    headers={
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    assert create_journal_res.status_code == 200
    assert len(create_journal_res.json()) == 0
    
def test_get_journal():
    # Valid register
    email = f'email@email{random.randint(1, 100000)}.com'
    response = client.post(
    '/auth/register',
    json={
        "email": email,
        "display_name": name,
        "password": password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })
    assert response.status_code == 201
    
    # Try to login
    response = client.post(
    '/auth/login',
    data={
        "username": email,
        "password": password,
    })
    assert response.status_code == 200
    
    journal = {
        "course_code": "OPTM8512/21",
        "case": {
            "summary": "Test"
        },
        "self_eval": {
            "good": "qwq",
            "improve": "awa",
        },
        "extras": {
            "cl_type_other_text": ""
        }
    }
    # Use valid token
    create_journal_res = client.post(
    '/journals/',
    json=journal,
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    
    assert create_journal_res.status_code == 201
    
    create_journal_res = client.get(
    f'/journals/{create_journal_res.json()["id"]}',
    headers={
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    assert create_journal_res.status_code == 200
    
def test_modify_journal():
    # Valid register
    email = f'email@email{random.randint(1, 100000)}.com'
    response = client.post(
    '/auth/register',
    json={
        "email": email,
        "display_name": name,
        "password": password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })
    assert response.status_code == 201
    
    # Try to login
    response = client.post(
    '/auth/login',
    data={
        "username": email,
        "password": password,
    })
    assert response.status_code == 200
    
    journal = {
        "course_code": "OPTM8512/21",
        "case": {
            "summary": "Test"
        },
        "self_eval": {
            "good": "qwq",
            "improve": "awa",
        },
        "extras": {
            "cl_type_other_text": ""
        }
    }
    # Use valid token
    create_journal_res = client.post(
    '/journals/',
    json=journal,
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    
    assert create_journal_res.status_code == 201
    
    create_journal_res = client.get(
    f'/journals/{create_journal_res.json()["id"]}',
    headers={
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    assert create_journal_res.status_code == 200
    journal = {
        "case": {
            "summary": "Test2"
        },
    }
    # Use valid token
    create_journal_res = client.put(
    f'/journals/{create_journal_res.json()["id"]}',
    json=journal,
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    
    assert create_journal_res.status_code == 200
    
    create_journal_res = client.get(
    f'/journals/{create_journal_res.json()["id"]}',
    headers={
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    print(create_journal_res.json())
    assert create_journal_res.status_code == 200
    assert create_journal_res.json()["case_summary"] == "Test2"
    
    
def test_modify_journal_fail():
    # Valid register
    email = f'email@email{random.randint(1, 100000)}.com'
    response = client.post(
    '/auth/register',
    json={
        "email": email,
        "display_name": name,
        "password": password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })
    assert response.status_code == 201
    
    # Try to login
    response = client.post(
    '/auth/login',
    data={
        "username": email,
        "password": password,
    })
    assert response.status_code == 200
    
    journal = {
        "course_code": "OPTM8512/21",
        "case": {
            "summary": "Test"
        },
        "self_eval": {
            "good": "qwq",
            "improve": "awa",
        },
        "extras": {
            "cl_type_other_text": ""
        }
    }
    # Use valid token
    create_journal_res = client.post(
    '/journals/',
    json=journal,
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    
    assert create_journal_res.status_code == 201
    
    create_journal_res = client.get(
    f'/journals/{create_journal_res.json()["id"]}',
    headers={
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    assert create_journal_res.status_code == 200
    journal = {
        "course_code": "OPTM8512/21",
    }
    # Use valid token
    create_journal_res = client.put(
    f'/journals/{create_journal_res.json()["id"]}',
    json=journal,
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    
    assert create_journal_res.status_code == 200
    
    update_journal_res = client.get(
    f'/journals/{create_journal_res.json()["id"]}',
    headers={
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    assert update_journal_res.status_code == 422
    
    get_journal_res = client.get(
    f'/journals/123445',
    headers={
        'Authorization': f'Bearer {response.json()["access_token"]}'
    })
    assert get_journal_res.status_code == 404