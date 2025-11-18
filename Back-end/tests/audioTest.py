import random
import requests

test_email = f"test@test{random.randint(1,65535)}.com"
test_name = "Test User"
test_password = "TestPassword@123"

# Test register
regres = requests.post(
    'http://localhost:18000/auth/register',
    json={
        "email": test_email,
        "display_name": test_name,
        "password": test_password,
        "role": "supervisor"
    },
    headers={
        'Content-Type': 'application/json'
    })

reg_json = regres.json()
if "id" not in reg_json:
    print("Register Failed")
else:
    print("Register Success")

# Test login
loginres = requests.post(
    'http://localhost:18000/auth/login',
    data={
        "username": test_email,
        "password": test_password,
    })

login_json = loginres.json()
if "user_id" not in login_json:
    print("Login Failed")
else:
    print("Login Success")

# Test create journal

journal = {
    "course_code": "OPTM8512/22",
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

create_journal_res = requests.post(
    'http://localhost:18000/journals/',
    json=journal,
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {login_json["access_token"]}'
    })
create_journal_json = create_journal_res.json()

if "id" not in create_journal_json:
    print("Create Failed")
else:
    print("Create Success")

submit_journal_res = requests.post(
    f'http://localhost:18000/journals/{create_journal_json["id"]}/submit',
    json=journal,
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {login_json["access_token"]}'
    })
submit_journal_json = submit_journal_res.json()

if "id" not in submit_journal_json:
    print("Submit Failed")
else:
    print("Submit Success")

feedback_res = requests.post(
    f'http://localhost:18000/feedback/journals/{submit_journal_json["id"]}/feedback',
    json={
        "text": "feedback",
        "rating": 2},
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {login_json["access_token"]}'
    })
feedback_json = feedback_res.json()

if "id" not in feedback_json:
    print("Feedback Failed")
else:
    print("Feedback Success")

files = {"file": open('./test.mp3', 'rb')}

feedback_audio_res = requests.post(
    f'http://localhost:18000/feedback/feedback/{feedback_json["id"]}/audio',
    files=files,
    headers={
        'Authorization': f'Bearer {login_json["access_token"]}'
    })
feedback_audio_json = feedback_audio_res.json()
if "url" not in feedback_audio_json:
    print("Feedback Upload audio Failed")
else:
    print("Feedback Upload audio Success")
    
feedback_audio_trans_res = requests.post(
    f'http://localhost:18000/feedback/feedback/{feedback_json["id"]}/transcribe',
    headers={
        'Authorization': f'Bearer {login_json["access_token"]}'
    })
feedback_audio_trans_json = feedback_audio_trans_res.json()

if "text" not in feedback_audio_trans_json:
    print("Feedback Transcribe Failed")
else:
    print("Feedback Transcribe Success")
    print(feedback_audio_trans_json['text'])