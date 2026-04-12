import re
with open('C:/HCMUS/CAREER_PROJECT/agentic-career-recommendation-system/src/career_dna_poc/test_ui_assessment.html', encoding='utf-8') as f:
    html = f.read()

# Check for official O*NET Vietnamese translations
official_items = [
    'tôi thích làm tủ bếp',
    'tôi thích sửa chữa máy giặt',
    'tôi thích lắp ráp linh kiện',
    'tôi thích nghiên cứu phát triển thuốc',
    'tôi thích viết truyện ngắn',
    'tôi thích giảng dạy',
    'tôi thích bán hàng',
    'tôi thích sắp xếp hồ sơ',
]
print('=== OFFICIAL O*NET ITEMS CHECK ===')
for item in official_items:
    found = item.lower() in html.lower().replace('&#x27;', "'").replace('&quot;', '"')
    status = '[OK]' if found else '[MISSING]'
    print(f'  {status} {item}')

# Also show the actual rendered RIASEC items
print('\n=== RENDERED RIASEC ITEMS (first 10) ===')
items = re.findall(r'<span class="question-id">(.*?)</span>\s*(.*?)\s*</p>', html, re.DOTALL)
for i, (item_id, text) in enumerate(items[:10]):
    text = text.strip()
    print(f'  {item_id}: {text}')
