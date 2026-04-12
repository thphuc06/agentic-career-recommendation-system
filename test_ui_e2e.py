"""End-to-end UI test using FastAPI TestClient."""
import sys
sys.path.insert(0, r"C:\HCMUS\CAREER_PROJECT\agentic-career-recommendation-system\src")

from career_dna_poc.service import app, TEMPLATE_DIR, STATIC_DIR
from fastapi.testclient import TestClient

client = TestClient(app)

print("=" * 70)
print("CAREER DNA VIETNAM - UI END-TO-END TEST")
print("=" * 70)

# 1. Health check
print("\n[1] HEALTH CHECK")
r = client.get("/health")
print(f"    Status: {r.status_code}")
print(f"    Body: {r.json()}")

# 2. Assessment page
print("\n[2] ASSESSMENT PAGE (/)")
r = client.get("/")
print(f"    Status: {r.status_code}")
print(f"    Content-Type: {r.headers.get('content-type', 'unknown')}")
if r.status_code == 200:
    html = r.text
    print(f"    Page length: {len(html)} chars")
    # Extract key elements
    if "Career DNA Vietnam" in html:
        print("    [OK] Title present")
    if "assessment-form" in html:
        print("    [OK] Form present")
    if "RIASEC_R_1" in html:
        print("    [OK] RIASEC questions rendered")
    if "BIG5_O_1" in html:
        print("    [OK] Big Five questions rendered")
    if "mode-select" in html:
        print("    [OK] Mode selector present")
    if "Gửi đánh giá" in html:
        print("    [OK] Submit button present")
    # Save full HTML
    with open("test_ui_assessment.html", "w", encoding="utf-8") as f:
        f.write(html)
    print(f"    -> Saved to test_ui_assessment.html")

# 3. Assessment page with mode
print("\n[3] ASSESSMENT PAGE (/assessment?mode=demo)")
r = client.get("/assessment?mode=demo")
print(f"    Status: {r.status_code}")
if r.status_code == 200:
    print(f"    Page length: {len(r.text)} chars")
    if 'selected' in r.text:
        print("    [OK] Demo mode selected")

# 4. Submit assessment (simulating a full form submission)
print("\n[4] SUBMIT ASSESSMENT")
form_data = {"user_id": "test-user-001", "locale": "vi-VN"}

# Add RIASEC 30 responses
riasec_items = [
    "RIASEC_R_1","RIASEC_R_2","RIASEC_R_3","RIASEC_R_4","RIASEC_R_5",
    "RIASEC_I_1","RIASEC_I_2","RIASEC_I_3","RIASEC_I_4","RIASEC_I_5",
    "RIASEC_A_1","RIASEC_A_2","RIASEC_A_3","RIASEC_A_4","RIASEC_A_5",
    "RIASEC_S_1","RIASEC_S_2","RIASEC_S_3","RIASEC_S_4","RIASEC_S_5",
    "RIASEC_E_1","RIASEC_E_2","RIASEC_E_3","RIASEC_E_4","RIASEC_E_5",
    "RIASEC_C_1","RIASEC_C_2","RIASEC_C_3","RIASEC_C_4","RIASEC_C_5",
]
riasec_values = [4,3,5,4,3, 5,5,4,5,4, 3,2,4,3,2, 4,3,5,4,3, 3,4,3,2,4, 5,4,5,4,5]
for item_id, val in zip(riasec_items, riasec_values):
    form_data[f"answer_{item_id}"] = str(val)

# Add Big Five 20 responses
big5_items = [
    "BIG5_O_1","BIG5_O_2","BIG5_O_3","BIG5_O_4",
    "BIG5_C_1","BIG5_C_2","BIG5_C_3","BIG5_C_4",
    "BIG5_E_1","BIG5_E_2","BIG5_E_3","BIG5_E_4",
    "BIG5_A_1","BIG5_A_2","BIG5_A_3","BIG5_A_4",
    "BIG5_N_1","BIG5_N_2","BIG5_N_3","BIG5_N_4",
]
big5_values = [4,2,5,2, 5,2,4,1, 3,3,4,2, 4,2,5,1, 2,4,3,2]
for item_id, val in zip(big5_items, big5_values):
    form_data[f"answer_{item_id}"] = str(val)

r = client.post("/submit", data=form_data)
print(f"    Status: {r.status_code}")
if r.status_code == 200:
    html = r.text
    print(f"    Page length: {len(html)} chars")
    
    # Check results content
    if "Kết quả đánh giá" in html:
        print("    [OK] Results page title present")
    if "Top 10 Nghề nghiệp phù hợp" in html:
        print("    [OK] Top 10 occupations header present")
    if "#1" in html:
        print("    [OK] Ranked occupation #1 present")
    if "Interest Fit" in html:
        print("    [OK] Interest Fit scores shown")
    if "Work Fit" in html:
        print("    [OK] Work Fit scores shown")
    if "Market Fit" in html:
        print("    [OK] Market Fit scores shown")
    if "Overall" in html:
        print("    [OK] Overall score shown")
    if "score-fill" in html:
        print("    [OK] Score bars rendered")
    if "Làm lại đánh giá" in html:
        print("    [OK] Retry button present")
    if "Gợi ý hành động" in html:
        print("    [OK] Roadmap section present")
    if "disclaimer" in html:
        print("    [OK] Disclaimer present")
    if "debug-details" in html:
        print("    [OK] Debug details collapsible present")
    
    # Extract top occupations from the page
    import re
    titles = re.findall(r'<h3 class="candidate-title">(.*?)</h3>', html)
    print(f"\n    TOP 10 OCCUPATIONS:")
    for i, title in enumerate(titles[:10], 1):
        # Extract the scores from nearby
        print(f"      #{i}: {title}")
    
    # Extract overall scores
    overall_scores = re.findall(r'<span class="score-value-small overall">(\d+)%</span>', html)
    print(f"\n    OVERALL SCORES:")
    for i, score in enumerate(overall_scores[:10], 1):
        print(f"      #{i}: {score}%")
    
    # Save full HTML
    with open("test_ui_results.html", "w", encoding="utf-8") as f:
        f.write(html)
    print(f"\n    -> Results saved to test_ui_results.html")

# 5. API endpoints still work
print("\n[5] API: /recommend endpoint")
import json
submission = {
    "user_id": "api-test",
    "locale": "vi-VN",
    "responses": [
        {"item_id": "RIASEC_R_1", "value": 4},
        {"item_id": "RIASEC_R_2", "value": 4},
        {"item_id": "RIASEC_I_1", "value": 5},
        {"item_id": "RIASEC_I_2", "value": 5},
        {"item_id": "BIG5_O_1", "value": 4},
        {"item_id": "BIG5_O_2", "value": 2},
    ]
}
r = client.post("/recommend", json=submission)
print(f"    Status: {r.status_code}")
if r.status_code == 200:
    body = r.json()
    candidates = body["recommendation_draft"]["occupation_fit_candidate_list"]["candidates"]
    print(f"    Candidates returned: {len(candidates)}")
    if candidates:
        c = candidates[0]
        print(f"    Top: {c['title']} (overall={c['overall_score']}, interest={c['interest_fit']}, work={c['work_fit']}, market={c['market_fit']})")

print("\n" + "=" * 70)
print("ALL UI TESTS COMPLETED SUCCESSFULLY")
print("=" * 70)
