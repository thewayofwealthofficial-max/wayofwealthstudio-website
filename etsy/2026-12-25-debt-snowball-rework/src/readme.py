"""README.pdf for the Debt Snowball vs Avalanche Calculator download (house look via etsy/lib/pdfbook.py, pattern from the 23 Dec build)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import pdfbook
from pdfbook import Book, EMAIL, BOOK
from reportlab.lib.pagesizes import A4
pdfbook.NAME = 'Debt Snowball vs Avalanche Calculator'
b = Book(os.path.join(HERE, '..', 'out', 'README.pdf'), A4)
b.new_page(title='README: start here')
b.text('Thank you for buying the Debt Snowball vs Avalanche Calculator from Way of Wealth Studio. List up to 20 debts and one extra amount you can pay '
       'each month, and it builds a month-by-month payoff plan for the snowball method, the avalanche method and your own order, side by side: '
       'your debt-free date, total interest, interest saved and months saved compared with paying only the minimums. Any currency, anywhere in the world.', 10.5)
b.h2("What's in your download")
for t in ['Debt Snowball vs Avalanche Calculator - BLANK (start here).xlsx: the one you fill in with your own debts.',
          'Debt Snowball vs Avalanche Calculator - EXAMPLE (filled in).xlsx: a finished plan for a made-up person, Sam, with 8 debts and a year of '
          'payments logged, so you can see every tab and chart working. Look, then open the BLANK file.',
          'This README.']:
    b.text('•  ' + t, 9.8, gap=3)
b.y -= 6; b.h2('Set up in 5 steps (also on the Start Here tab)')
for i, t in enumerate(['Settings: pick your currency symbol, type the extra you can pay each month and the first month of your plan. Answer the '
                       '5-question method check, then pick Snowball, Avalanche or My own order.',
                       'Debts: list up to 20 debts with the balance today, the APR (yearly interest rate) and the minimum payment. A cross shows if a minimum does not cover the interest.',
                       'Dashboard and Compare: see your debt-free date and both methods side by side. The Snowball, Avalanche and Custom Plan tabs show every month and the order to pay.',
                       'Payment Log: log each payment (and the new balance when your statement arrives). The Payoff Tracker shows your progress and a PAID OFF stamp per debt.',
                       'Once a month, open the Monthly Money Check-in: read your month in plain words and answer 5 short questions.'], 1):
    b.text(f'{i}.  ' + t, 9.8, gap=3)
b.y -= 6; b.h2('Open it in Google Sheets (free)')
for t in ['Go to drive.google.com, click New > File upload, and upload the BLANK .xlsx file.',
          'Open it, then choose File > Save as Google Sheets. Work in the Google Sheets copy.',
          'Move between tabs with the tab bar along the bottom of the screen (links between tabs do not carry over to Sheets).']:
    b.text('•  ' + t, 9.8, gap=3)
b.y -= 6; b.h2('Open it in Excel')
b.text('Double-click the BLANK file. Works in Excel 2016 or newer: no Microsoft 365 needed, no macros, no add-ins. Pale yellow boxes are for typing; '
       'white boxes work themselves out and are locked so nothing breaks (Review > Unprotect Sheet, no password).', 9.8)
b.footer()
b.new_page(title='Good to know')
for t in ['Snowball: pay the minimum on every debt and put everything extra on the smallest balance. When it is gone, its payment rolls on to the next smallest. '
          'Quick wins keep many people going. Avalanche: the same, but highest interest rate first. It usually costs the least interest.',
          'How the plans are worked out: interest each month is the balance times APR / 12, minimum payments are fixed amounts, and the total you pay each '
          'month stays the same (all your minimums plus your extra). The plans run for up to 360 months (30 years). Your lender may work interest out '
          'slightly differently (daily interest, minimums that fall as the balance falls), so treat the dates as a close guide and log your real balances.',
          'Warnings: a cross on the Debts tab means a minimum payment does not cover that debt\'s interest. If a plan does not finish within 30 years, '
          'the Dashboard and plan tabs say so: raise a minimum or the extra amount.',
          'Any Excel language: amounts written in sentences use your computer\'s own separators (1,234 or 1.234). Month names in the file are in English.',
          'General information, not financial advice. For personal use only. Please do not share or resell the files.']:
    b.text('•  ' + t, 9.8, gap=3)
b.y -= 6; b.h2('Questions and help')
b.text('Email ' + EMAIL + ' and Joel will help.', 9.8)
b.text('Want help with your cash flow? Book a free Cash Flow Session: ' + BOOK, 9.8)
b.c.linkURL(BOOK, (b.M, b.y - 4, b.W - b.M, b.y + 30), relative=0)
b.footer(); b.c.save()
print('saved README.pdf')
