# Student Loan Repayment Tracker UK 4477099255 - real product in use (FIXED file): the Setup answers, then this year's
# salary typed into the Payment Log month by month, the deduction and balance working themselves out, dashboard before/after.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rend import render
from vidlib import *
SRC=sys.argv[1]; OUTDIR=sys.argv[2]
sal=[('C6',2667),('C7',2667),('C8',2667),('C9',2900)]
def ed(i):
    def f(wb):
        for k,v in sal[:i]: wb['Payment Log'][k]=v
    return f
R=lambda i,sheet,area,**k: render(SRC,sheet,area,edit=ed(i),**k)
F=lambda im,t,s,b=None,lab=None: frame(im,t,s,hl=b,maxw=1010,label=lab)
r=Reel()
card,_=R(4,'Payment Log','B5:D10')
h=title_card(['Student Loan Tracker UK'],'Know what you really pay, and why',card,label='title')
r.hold(h,1.4)
T=('Log your pay each month','The deduction works itself out')
for i,sec in ((0,1.0),(1,1.1),(2,0.9),(3,0.9),(4,1.6)):
    row=6+max(i-1,0)
    im,b=R(i,'Payment Log','B5:D10',mark=f'C{row}:D{row}' if i else None); r.hold(F(im,*T,b,'log'),sec)
im,b=R(4,'Payment Log','B5:H10',hide_cols=('C','D','E','F','G'),mark='H9:H9')
r.hold(F(im,'Your balance, tracked','Interest and payments, month by month',b,'balance'),1.9)
a,_=R(0,'Dashboard','B8:C8'); bb,b=R(4,'Dashboard','B8:C8',mark='C8:C8')
r.hold(F(a,'Your dashboard','Before: nothing logged',None,'dash'),1.1)
r.hold(F(bb,'Dashboard updates','Total paid so far, always current',b,'dash'),1.7)
r.hold(h,1.5)
out=f'{OUTDIR}/Student Loan Repayment Tracker UK 4477099255 - video NEW.mp4'
print(r.save(out,'/tmp/claude-0/vr/frames_sl')); print(sorted(set(LOG)))
