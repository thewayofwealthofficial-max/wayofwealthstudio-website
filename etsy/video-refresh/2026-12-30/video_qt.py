# Self Employed Quarterly Tax Estimator 4480979288 - real product in use (FIXED UK file): Q1 and Q2 already logged,
# this quarter's income and two expenses typed in, the quarter's tax pot works itself out, dashboard before/after.
# Zoomed views hide the other quarters' columns so table text stays readable on a phone (the cells shown are the real file).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rend import render
from vidlib import *
SRC=sys.argv[1]; OUTDIR=sys.argv[2]
Q12={'C6':8200,'C7':600,'C12':150,'C13':220,'C14':310,'C15':90,'C16':120,
     'D6':9100,'D7':450,'D12':150,'D13':260,'D14':80,'D15':90,'D16':140}
steps=[{}, {'E6':9500}, {'E6':9500,'E7':1200}, {'E6':9500,'E7':1200,'E13':340}, {'E6':9500,'E7':1200,'E13':340,'E14':180}]
def ed(i):
    def f(wb):
        ws=wb['Quarterly Log']
        for k,v in {**Q12,**steps[i]}.items(): ws[k]=v
    return f
R=lambda i,sheet,area,**k: render(SRC,sheet,area,edit=ed(i),**k)
Q3=('C','D','F','G'); YR=('C','D','E','F')
F=lambda im,t,s,b=None,lab=None: frame(im,t,s,hl=b,maxw=1010,label=lab)
r=Reel()
card,_=R(4,'Quarterly Log','B20:E24',hide_cols=Q3)
h=title_card(['Quarterly Tax Estimator'],'Know what to set aside, every quarter',card,label='title')
r.hold(h,1.4)
T=("Add this quarter's income",'Q1 and Q2 are already in')
for i,row,sec in ((0,6,0.6),(1,6,0.8),(2,7,1.0)):
    im,b=R(i,'Quarterly Log','B4:E9',hide_cols=Q3,mark=f'E{row}:E{row}'); r.hold(F(im,*T,b,'income'),sec)
im,b=R(2,'Quarterly Log','B4:G9',hide_cols=YR,mark='G9:G9'); r.hold(F(im,'The year adds up','No sums to write',b,'year'),1.0)
T=('Then your expenses','Travel, software, the lot')
for i,row,sec in ((2,13,0.5),(3,13,0.8),(4,14,1.0)):
    im,b=R(i,'Quarterly Log','B11:E18',hide_cols=Q3,mark=f'E{row}:E{row}'); r.hold(F(im,*T,b,'exp'),sec)
im,b=R(4,'Quarterly Log','B20:E24',hide_cols=Q3,mark='E24:E24')
r.hold(F(im,"This quarter's tax share",'Its share of the year, plus 10%',b,'summary'),1.9)
a,_=R(0,'Dashboard','B4:D5',hide_cols=('B','C')); bb,b=R(4,'Dashboard','B4:D5',hide_cols=('B','C'),mark='D4:D5')
r.hold(F(a,'Your dashboard','Net profit before this quarter',None,'dash'),1.1)
r.hold(F(bb,'Dashboard updates','Net profit after, ready for your return',b,'dash'),1.8)
r.hold(h,1.5)
out=f'{OUTDIR}/Self Employed Quarterly Tax Estimator 4480979288 - video NEW.mp4'
print(r.save(out,'/tmp/claude-0/vr/frames_qt')); print(sorted(set(LOG)))
