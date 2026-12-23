"""README.pdf for the 50/30/20 Budget Spreadsheet download (house look via etsy/lib/pdfbook.py)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import pdfbook
from pdfbook import Book, EMAIL, BOOK, MUTED
from reportlab.lib.pagesizes import A4
pdfbook.NAME = '50/30/20 Budget Spreadsheet'
b = Book(os.path.join(HERE, '..', 'out', 'README.pdf'), A4)
b.new_page(title='README: start here')
b.text('Thank you for buying the 50/30/20 Budget Spreadsheet from Way of Wealth Studio. It splits your take-home pay into needs, wants and '
       'savings & debt, shows what is left to spend each month, and keeps all 12 months, your goals and your net worth in one file. '
       'Any currency, anywhere in the world.', 10.5)
b.h2("What's in your download")
for t in ['50-30-20 Budget Spreadsheet - BLANK (start here).xlsx: the one you fill in with your own numbers.',
          '50-30-20 Budget Spreadsheet - EXAMPLE (filled in).xlsx: a finished year for a made-up person, Sam, so you can see every tab and chart '
          'working. Look, then open the BLANK file.',
          'This README.']:
    b.text('•  ' + t, 9.8, gap=3)
b.y -= 6; b.h2('Set up in 5 steps (also on the Start Here tab)')
for i, t in enumerate(['Settings: pick your currency symbol and your split (50/30/20, 70/20/10, 60/20/20 or Custom). Type the year, your usual '
                       'take-home pay and your savings at the start of the year.',
                       'Settings, lower down: rename, add or delete categories, put each in a group (Income, Needs, Wants, Savings & debt) and type a monthly plan.',
                       'Transactions: log every payment in and out (date, what, category, amount). Any order. The group and month fill in for you.',
                       'Pick a month at the top of the Dashboard, Monthly Budget, Calendar or Check-in. Once a month, type what you own and owe on Year View for your net worth.',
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
for t in ['The 50/30/20 method: about half of your take-home pay for needs (rent, bills, food, transport, minimum debt payments), '
          'about 30% for wants, and at least 20% for savings and paying debt off early. If your rent is high, 70/20/10 or 60/20/20 may fit better: '
          'switch it in Settings and every target changes.',
          'Left to spend = income minus needs, wants and savings & debt logged so far that month.',
          'Calendar: every expense shows on its day (up to 4 a day, then "+ more"), with a small square for needs, a dot for wants and a triangle for savings & debt.',
          'Any Excel language: amounts written into cards and sentences use your computer\'s own separators (1,234 or 1.234), so comma-decimal versions of Excel (German, French, Spanish, Dutch, Italian) show them the local way. Table cells and charts follow your settings too. Month and weekday names in the file are in English.',
          'General information, not financial advice. For personal use only. Please do not share or resell the files.']:
    b.text('•  ' + t, 9.8, gap=3)
b.y -= 6; b.h2('Questions and help')
b.text('Email ' + EMAIL + ' and Joel will help.', 9.8)
b.text('Want help with your cash flow? Book a free Cash Flow Session: ' + BOOK, 9.8)
b.c.linkURL(BOOK, (b.M, b.y - 4, b.W - b.M, b.y + 30), relative=0)
b.footer(); b.c.save()
print('saved README.pdf')
