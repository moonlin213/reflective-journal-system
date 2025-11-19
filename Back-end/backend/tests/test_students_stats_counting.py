"""
test student statistics counting logic
verifies that total_journals and needs_feedback_count are calculated correctly
"""
import os
import sys

# add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

import requests
from backend.app.config import settings

BASE_URL = f"http://localhost:{settings.APP_PORT}"

# test credentials (from seed data)
TEST_STUDENT = {
    "email": "student@test.com",
    "password": "password"
}

TEST_SUPERVISOR = {
    "email": "supervisor@test.com",
    "password": "password"
}


def login(credentials: dict) -> str:
    """login and return access token"""
    response = requests.post(
        f"{BASE_URL}/auth/login",
        data={
            "username": credentials["email"],
            "password": credentials["password"]
        }
    )
    assert response.status_code == 200, f"login failed: {response.text}"
    data = response.json()
    return data["access_token"]


def get_student_stats(supervisor_token, student_name=None):
    """get student statistics from supervisor view"""
    headers = {"Authorization": f"Bearer {supervisor_token}"}
    params = {"page": 1, "pageSize": 100}
    if student_name:
        params["searchName"] = student_name
    
    response = requests.get(
        f"{BASE_URL}/users/students-stats",
        headers=headers,
        params=params
    )
    assert response.status_code == 200, f"failed to get stats: {response.text}"
    return response.json()


def create_journal(student_token, submit=False):
    """create a test journal, optionally submit it"""
    headers = {"Authorization": f"Bearer {student_token}"}
    
    journal_data = {
        "course_code": "OPTM8512/22",
        "consultation_date": "2025-11-19",
        "consultation_time": "10:00:00",
        "patient_initials": "TEST",
        "patient_age_years": 25,
        "case": {
            "summary": "Test case summary",
            "concluding_comments": "Test comments"
        },
        "self_eval": {
            "good": "Test good points",
            "improve": "Test improvements"
        },
        "extras": {
            "cl_type_id": 1
        },
        "custom_qas": []
    }
    
    # create journal
    response = requests.post(
        f"{BASE_URL}/journals",
        json=journal_data,
        headers=headers
    )
    assert response.status_code == 201, f"failed to create journal: {response.text}"
    journal = response.json()
    journal_id = journal["id"]
    
    # submit if requested
    if submit:
        response = requests.post(
            f"{BASE_URL}/journals/{journal_id}/submit",
            headers=headers
        )
        assert response.status_code == 200, f"failed to submit journal: {response.text}"
    
    return journal_id


def create_feedback(supervisor_token, journal_id):
    """create feedback for a journal"""
    headers = {"Authorization": f"Bearer {supervisor_token}"}
    
    feedback_data = {
        "text": "Test feedback",
        "rating": 4
    }
    
    response = requests.post(
        f"{BASE_URL}/feedback/journals/{journal_id}/feedback",
        json=feedback_data,
        headers=headers
    )
    assert response.status_code == 201, f"failed to create feedback: {response.text}"
    return response.json()["id"]


def test_initial_stats():
    """test 1: check initial stats for John Student"""
    print("\n=== test 1: check initial stats ===")
    
    supervisor_token = login(TEST_SUPERVISOR)
    stats = get_student_stats(supervisor_token, "John Student")
    
    if not stats:
        print("⚠️  no student found with name 'John Student'")
        return None
    
    student = stats[0]
    print(f"initial stats for {student['display_name']}:")
    print(f"  total_journals (submitted): {student['total_journals']}")
    print(f"  needs_feedback_count: {student['needs_feedback_count']}")
    
    return student


def test_draft_journal_not_counted():
    """test 2: draft journals should NOT be counted in total_journals"""
    print("\n=== test 2: draft journals not counted ===")
    
    student_token = login(TEST_STUDENT)
    supervisor_token = login(TEST_SUPERVISOR)
    
    # get initial stats
    initial_stats = get_student_stats(supervisor_token, "John Student")
    if not initial_stats:
        print("⚠️  skipping test - no student found")
        return
    
    initial_total = initial_stats[0]['total_journals']
    
    # create a DRAFT journal (not submitted)
    journal_id = create_journal(student_token, submit=False)
    print(f"created draft journal: {journal_id}")
    
    # check stats again
    new_stats = get_student_stats(supervisor_token, "John Student")
    new_total = new_stats[0]['total_journals']
    
    assert new_total == initial_total, \
        f"draft journal should NOT be counted! expected {initial_total}, got {new_total}"
    
    print(f"✅ draft journal correctly NOT counted")
    print(f"   total_journals: {initial_total} → {new_total} (no change)")


def test_submitted_journal_counted():
    """test 3: submitted journals SHOULD be counted"""
    print("\n=== test 3: submitted journals counted ===")
    
    student_token = login(TEST_STUDENT)
    supervisor_token = login(TEST_SUPERVISOR)
    
    # get initial stats
    initial_stats = get_student_stats(supervisor_token, "John Student")
    if not initial_stats:
        print("⚠️  skipping test - no student found")
        return
    
    initial_total = initial_stats[0]['total_journals']
    initial_needs_feedback = initial_stats[0]['needs_feedback_count']
    
    # create and SUBMIT a journal
    journal_id = create_journal(student_token, submit=True)
    print(f"created and submitted journal: {journal_id}")
    
    # check stats again
    new_stats = get_student_stats(supervisor_token, "John Student")
    new_total = new_stats[0]['total_journals']
    new_needs_feedback = new_stats[0]['needs_feedback_count']
    
    assert new_total == initial_total + 1, \
        f"submitted journal should be counted! expected {initial_total + 1}, got {new_total}"
    assert new_needs_feedback == initial_needs_feedback + 1, \
        f"submitted journal without feedback should need feedback! expected {initial_needs_feedback + 1}, got {new_needs_feedback}"
    
    print(f"✅ submitted journal correctly counted")
    print(f"   total_journals: {initial_total} → {new_total} (+1)")
    print(f"   needs_feedback_count: {initial_needs_feedback} → {new_needs_feedback} (+1)")
    
    return journal_id


def test_feedback_reduces_needs_count():
    """test 4: adding feedback should reduce needs_feedback_count"""
    print("\n=== test 4: feedback reduces needs_feedback_count ===")
    
    student_token = login(TEST_STUDENT)
    supervisor_token = login(TEST_SUPERVISOR)
    
    # create and submit a journal
    journal_id = create_journal(student_token, submit=True)
    print(f"created submitted journal: {journal_id}")
    
    # get stats before feedback
    stats_before = get_student_stats(supervisor_token, "John Student")
    needs_before = stats_before[0]['needs_feedback_count']
    total_before = stats_before[0]['total_journals']
    
    # add feedback
    feedback_id = create_feedback(supervisor_token, journal_id)
    print(f"added feedback: {feedback_id}")
    
    # get stats after feedback
    stats_after = get_student_stats(supervisor_token, "John Student")
    needs_after = stats_after[0]['needs_feedback_count']
    total_after = stats_after[0]['total_journals']
    
    assert needs_after == needs_before - 1, \
        f"needs_feedback_count should decrease by 1! expected {needs_before - 1}, got {needs_after}"
    assert total_after == total_before, \
        f"total_journals should not change! expected {total_before}, got {total_after}"
    
    print(f"✅ feedback correctly reduces needs_feedback_count")
    print(f"   needs_feedback_count: {needs_before} → {needs_after} (-1)")
    print(f"   total_journals: {total_before} → {total_after} (no change)")


def test_multiple_scenarios():
    """test 5: comprehensive scenario with multiple journals"""
    print("\n=== test 5: comprehensive scenario ===")
    
    student_token = login(TEST_STUDENT)
    supervisor_token = login(TEST_SUPERVISOR)
    
    # get initial state
    initial_stats = get_student_stats(supervisor_token, "John Student")
    if not initial_stats:
        print("⚠️  skipping test - no student found")
        return
    
    initial_total = initial_stats[0]['total_journals']
    initial_needs = initial_stats[0]['needs_feedback_count']
    
    print(f"initial state:")
    print(f"  total_journals: {initial_total}")
    print(f"  needs_feedback_count: {initial_needs}")
    
    # scenario: create 2 drafts, 3 submitted (2 without feedback, 1 with feedback)
    print("\ncreating test journals...")
    
    # 2 drafts (should NOT affect counts)
    create_journal(student_token, submit=False)
    create_journal(student_token, submit=False)
    
    # 2 submitted without feedback (should increase both counts)
    create_journal(student_token, submit=True)
    create_journal(student_token, submit=True)
    
    # 1 submitted with feedback (should increase total but not needs)
    journal_with_feedback = create_journal(student_token, submit=True)
    create_feedback(supervisor_token, journal_with_feedback)
    
    # check final stats
    final_stats = get_student_stats(supervisor_token, "John Student")
    final_total = final_stats[0]['total_journals']
    final_needs = final_stats[0]['needs_feedback_count']
    
    expected_total = initial_total + 3  # 3 submitted journals
    expected_needs = initial_needs + 2  # 2 submitted without feedback
    
    print(f"\nexpected results:")
    print(f"  total_journals: {expected_total} (initial {initial_total} + 3 submitted)")
    print(f"  needs_feedback_count: {expected_needs} (initial {initial_needs} + 2 without feedback)")
    
    print(f"\nactual results:")
    print(f"  total_journals: {final_total}")
    print(f"  needs_feedback_count: {final_needs}")
    
    assert final_total == expected_total, \
        f"total_journals mismatch! expected {expected_total}, got {final_total}"
    assert final_needs == expected_needs, \
        f"needs_feedback_count mismatch! expected {expected_needs}, got {final_needs}"
    
    print(f"\n✅ comprehensive scenario passed!")


def main():
    """run all tests"""
    print("=" * 70)
    print("testing student statistics counting logic")
    print("=" * 70)
    print("\nrules:")
    print("  - total_journals = count of SUBMITTED journals")
    print("  - needs_feedback_count = count of SUBMITTED journals WITHOUT feedback")
    print("  - draft journals are NOT counted")
    
    try:
        test_initial_stats()
        test_draft_journal_not_counted()
        test_submitted_journal_counted()
        test_feedback_reduces_needs_count()
        test_multiple_scenarios()
        
        print("\n" + "=" * 70)
        print("✅ all tests passed!")
        print("=" * 70)
        print("\nconclusion:")
        print("  ✓ only submitted journals are counted in total_journals")
        print("  ✓ draft journals are correctly ignored")
        print("  ✓ needs_feedback_count only includes submitted journals without feedback")
        print("  ✓ adding feedback correctly updates the counts")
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

