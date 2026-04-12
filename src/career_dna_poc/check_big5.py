with open('C:/HCMUS/CAREER_PROJECT/agentic-career-recommendation-system/src/career_dna_poc/test_ui_assessment.html', encoding='utf-8') as f:
    html = f.read()

# Check for official Mini-IPIP Vietnamese translations
official_items = [
    'linh hồn của bữa tiệc',
    'nói chuyện với nhiều người',
    'đồng cảm với cảm xúc',
    'hoàn thành việc vặt ngay',
    'thay đổi tâm trạng',
    'trí tưởng tượng phong phú',
]
print('=== OFFICIAL MINI-IPIP ITEMS CHECK ===')
for item in official_items:
    found = item.lower() in html.lower()
    status = '[OK]' if found else '[MISSING]'
    print(f'  {status} {item}')

import re
print('\n=== RENDERED BIG FIVE ITEMS ===')
items = re.findall(r'<span class="question-id">(BIG5.*?)</span>\s*(.*?)\s*</p>', html, re.DOTALL)
for item_id, text in items:
    text = text.strip()
    print(f'  {item_id}: {text}')
