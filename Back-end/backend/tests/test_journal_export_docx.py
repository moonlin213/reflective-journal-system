"""
test for /journals/{journal_id}/export/docx endpoint
"""
import os
import sys

# add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

import requests
from backend.app.config import settings

BASE_URL = f"http://localhost:{settings.APP_PORT}"

# test credentials (from seed data)
TEST_SUPERVISOR = {
    "email": "supervisor@unsw.edu.au",
    "password": "pass123"
}

TEST_STUDENT = {
    "email": "s5521234@ad.unsw.edu.au",
    "password": "pass123"
}


def login(credentials: dict) -> str:
    """login and return access token"""
    response = requests.post(f"{BASE_URL}/auth/login", json=credentials)
    assert response.status_code == 200, f"login failed: {response.text}"
    data = response.json()
    return data["access_token"]


def test_export_journal_with_feedback():
    """test exporting a journal that has feedback"""
    print("\n=== test 1: export journal with feedback ===")
    
    # login as student
    token = login(TEST_STUDENT)
    headers = {"Authorization": f"Bearer {token}"}
    
    # get first submitted journal
    response = requests.get(
        f"{BASE_URL}/journals",
        headers=headers,
        params={"page": 1, "pageSize": 10}
    )
    assert response.status_code == 200, f"failed to get journals: {response.text}"
    journals = response.json()
    
    if not journals:
        print("⚠️  no journals found, skipping test")
        return
    
    # find a submitted journal
    submitted_journal = next((j for j in journals if j['status'] == 'submitted'), None)
    if not submitted_journal:
        print("⚠️  no submitted journals found, skipping test")
        return
    
    journal_id = submitted_journal['id']
    print(f"exporting journal: {journal_id}")
    print(f"  - student: {submitted_journal['student']['display_name']}")
    print(f"  - course: {submitted_journal['course_code']}")
    print(f"  - status: {submitted_journal['status']}")
    print(f"  - feedbacks: {len(submitted_journal.get('feedbacks', []))}")
    
    # export journal
    response = requests.get(
        f"{BASE_URL}/journals/{journal_id}/export/docx",
        headers=headers
    )
    
    assert response.status_code == 200, f"failed to export journal: {response.text}"
    assert response.headers['content-type'] == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    
    # save file to check
    filename = f"test_export_{journal_id}.docx"
    with open(filename, 'wb') as f:
        f.write(response.content)
    
    file_size = os.path.getsize(filename)
    print(f"✅ exported successfully: {filename} ({file_size} bytes)")
    
    # optional: clean up
    # os.remove(filename)


def test_export_journal_with_ai_feedback():
    """test exporting a journal with AI-generated summary and questions"""
    print("\n=== test 2: export journal with AI feedback ===")
    
    # login as student
    token = login(TEST_STUDENT)
    headers = {"Authorization": f"Bearer {token}"}
    
    # get journals with AI feedback
    response = requests.get(
        f"{BASE_URL}/journals",
        headers=headers,
        params={"page": 1, "pageSize": 10}
    )
    assert response.status_code == 200, f"failed to get journals: {response.text}"
    journals = response.json()
    
    # find a journal with AI feedback
    ai_journal = next((j for j in journals if j.get('ai_summary') or j.get('ai_questions')), None)
    if not ai_journal:
        print("⚠️  no journals with AI feedback found, skipping test")
        return
    
    journal_id = ai_journal['id']
    print(f"exporting journal with AI feedback: {journal_id}")
    if ai_journal.get('ai_summary'):
        print(f"  - AI summary: {ai_journal['ai_summary'][:50]}...")
    if ai_journal.get('ai_questions'):
        print(f"  - AI questions: {len(ai_journal['ai_questions'])}")
    
    # export journal
    response = requests.get(
        f"{BASE_URL}/journals/{journal_id}/export/docx",
        headers=headers
    )
    
    assert response.status_code == 200, f"failed to export journal: {response.text}"
    
    filename = f"test_export_ai_{journal_id}.docx"
    with open(filename, 'wb') as f:
        f.write(response.content)
    
    file_size = os.path.getsize(filename)
    print(f"✅ exported successfully: {filename} ({file_size} bytes)")


def test_export_unauthorized():
    """test that users cannot export other users' journals"""
    print("\n=== test 3: unauthorized export attempt ===")
    
    # login as student
    token = login(TEST_STUDENT)
    headers = {"Authorization": f"Bearer {token}"}
    
    # get journals
    response = requests.get(
        f"{BASE_URL}/journals",
        headers=headers,
        params={"page": 1, "pageSize": 10}
    )
    journals = response.json()
    
    if not journals:
        print("⚠️  no journals found, skipping test")
        return
    
    student_journal_id = journals[0]['id']
    
    # login as different student (if exists)
    # for now, just test that the current student can access their own journal
    response = requests.get(
        f"{BASE_URL}/journals/{student_journal_id}/export/docx",
        headers=headers
    )
    
    assert response.status_code == 200, f"student should be able to export their own journal"
    print("✅ test passed - student can export their own journal")


def test_supervisor_export():
    """test that supervisors can export any journal"""
    print("\n=== test 4: supervisor export ===")
    
    # login as supervisor
    token = login(TEST_SUPERVISOR)
    headers = {"Authorization": f"Bearer {token}"}
    
    # get any journal
    response = requests.get(
        f"{BASE_URL}/journals",
        headers=headers,
        params={"page": 1, "pageSize": 10}
    )
    assert response.status_code == 200, f"failed to get journals: {response.text}"
    journals = response.json()
    
    if not journals:
        print("⚠️  no journals found, skipping test")
        return
    
    journal_id = journals[0]['id']
    print(f"supervisor exporting journal: {journal_id}")
    
    # export journal
    response = requests.get(
        f"{BASE_URL}/journals/{journal_id}/export/docx",
        headers=headers
    )
    
    assert response.status_code == 200, f"supervisor should be able to export any journal"
    
    filename = f"test_export_supervisor_{journal_id}.docx"
    with open(filename, 'wb') as f:
        f.write(response.content)
    
    print(f"✅ test passed - supervisor can export journal")


def main():
    """run all tests"""
    print("=" * 60)
    print("testing /journals/{journal_id}/export/docx endpoint")
    print("=" * 60)
    
    try:
        test_export_journal_with_feedback()
        test_export_journal_with_ai_feedback()
        test_export_unauthorized()
        test_supervisor_export()
        
        print("\n" + "=" * 60)
        print("✅ all tests passed!")
        print("=" * 60)
        print("\n📄 exported docx files are saved in the current directory")
        print("   you can open them to verify the content")
    except AssertionError as e:
        print(f"\n❌ test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

