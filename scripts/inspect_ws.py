import openpyxl
wb=openpyxl.load_workbook('C:/HCMUS/CAREER_PROJECT/agentic-career-recommendation-system/Work Styles.xlsx',read_only=True,data_only=True)
ws=wb.active
elements=set()
count=0
for row in ws.iter_rows(min_row=2,values_only=True):
    if row and len(row)>4 and row[4]=='WI':
        elements.add(row[3])
        count+=1
for e in sorted(elements):
    print(e)
print(f'Total unique work style elements: {len(elements)}, total rows: {count}')
wb.close()
