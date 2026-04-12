import re
with open('C:/HCMUS/CAREER_PROJECT/agentic-career-recommendation-system/src/career_dna_poc/test_ui_results.html', encoding='utf-8') as f:
    html = f.read()
# Extract roadmap
m = re.search(r'<ol class="roadmap-list">(.*?)</ol>', html, re.DOTALL)
if m:
    print('=== ROADMAP ===')
    items = re.findall(r'<li>(.*?)</li>', m.group(1), re.DOTALL)
    for i in items:
        print(f'  {i.strip()}')
# Extract dimension scores
m2 = re.search(r'<section class="scores-summary">', html, re.DOTALL)
if m2:
    end = html.find('</section>', m2.end())
    section = html[m2.start():end]
    labels = re.findall(r'<span class="score-label">(.*?)</span>', section)
    values = re.findall(r'<span class="score-value">(\d+)%</span>', section)
    print('\n=== DIMENSION SCORES ===')
    for l, v in zip(labels, values):
        print(f'  {l}: {v}%')
# Extract narrative
m3 = re.search(r'<p class="narrative-text">(.*?)</p>', html, re.DOTALL)
if m3:
    print('\n=== NARRATIVE ===')
    print(f'  {m3.group(1).strip()}')
# Extract all candidate titles and overall scores
titles = re.findall(r'<h3 class="candidate-title">(.*?)</h3>', html)
overalls = re.findall(r'<span class="score-value-small overall">(\d+)%</span>', html)
print('\n=== TOP 10 OCCUPATIONS ===')
for t, o in zip(titles, overalls):
    print(f'  {t}: {o}%')
