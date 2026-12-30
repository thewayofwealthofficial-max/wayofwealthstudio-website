# Fixes to the real download files found while filming (30 Dec 2026). Run on the originals from Drive.
import openpyxl, sys, os
SRC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
# 1) UK Quarterly Tax Estimator: Class 2 NI stopped being charged from 6 April 2024 (treated as paid), but the file still added GBP 179.40.
p=f'{SRC}/qt/Self_Employed_Quarterly_Tax_Estimator.xlsx'; wb=openpyxl.load_workbook(p)
pr=wb['Profile']; pr['C32']=0; pr['B32']='Estimated Class 2 NI (not charged since Apr 2024)'
pr['B7']='This determines which tax rules and NI classes apply to you. Sole traders pay Class 4 NI on profits (Class 2 is no longer charged). Limited company directors pay differently.'
db=wb['Dashboard']; db['D12']=0; db['B12']='Class 2 NI (not charged since Apr 2024)'
tb=wb['Tax Breakdown']; tb['C18']=0; tb['B18']='Class 2 NI'; tb['E18']='No longer charged since 6 April 2024 (treated as paid)'
tb['E8']='£12,570 for 2025/26 and 2026/27 (adjusted if other income)'
tb['B51']=tb['B51'].value.replace('2025/26 UK tax rates','2025/26 and 2026/27 UK tax rates (allowance and bands unchanged)')
#    Quarterly Log 'Estimated Tax This Quarter' was a flat 20% of profit (no allowance, no NI), so it disagreed with the Dashboard.
#    It is now each quarter's share of the Dashboard's yearly estimate, by profit. Label column widened so it is not cut off;
#    input cells use the label font (Calibri rendered thinner and smaller next to the serif labels).
import copy
q=wb['Quarterly Log']
for col in 'CDEF': q[f'{col}23']=f'=IFERROR(IF($G$21>0,Dashboard!$D$13*MAX(0,{col}21)/$G$21,0),0)'
q['B23']='Tax Share This Quarter'
wb['Dashboard']['B16']='Even Quarterly Amount (year ÷ 4)'
q.column_dimensions['B'].width=34
fn=q['B6'].font.name
for r in list(range(6,9))+list(range(12,18)):
    for col in 'CDEF':
        f=copy.copy(q[f'{col}{r}'].font); f.name=fn; f.sz=12; q[f'{col}{r}'].font=f
wb.save(f'{OUT}/Self_Employed_Quarterly_Tax_Estimator.xlsx')
# 2) UK Student Loan Tracker: the log starts Apr 2026, so Plan 2 uses the 2026/27 threshold the file's own Plan Reference tab gives (GBP 29,385);
#    contact email set to the shop's contact address.
p=f'{SRC}/sl/Student_Loan_Repayment_Tracker_UK.xlsx'; wb=openpyxl.load_workbook(p)
s=wb['Setup']; s['F7']=s['F7'].value.replace('C7="Plan 2",28470','C7="Plan 2",29385')
#    Overpayment Analyser: 'With Overpayment' left out the auto deduction (=C14+D14), so it showed GBP 0 a month and the whole
#    loan written off. It now adds the deduction and the overpayment. Setup questions were cut off: column B widened.
o=wb['Overpayment Analyser']; o['D15']='=D13+D14'; o['D16']=o['D16'].value.replace('=(C14+D14)*12','=D15*12')
s.column_dimensions['B'].width=60
s['E11']='Current interest rate'
pr=wb['Plan Reference']; pr['B2']='UK STUDENT LOAN PLAN REFERENCE (2025/26, Plan 2 threshold 2026/27)'; pr['D7']='£29,385'; pr['D8']='£2,449'
wb['Welcome']['B31']='joel@wayofwealthcoaching.com  |  @theway.ofwealth'
wb.save(f'{OUT}/Student_Loan_Repayment_Tracker_UK.xlsx')
print('ok')
