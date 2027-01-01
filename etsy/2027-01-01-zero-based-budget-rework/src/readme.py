"""README.pdf for the Zero-Based Budget Spreadsheet by Paycheck download (house look via etsy/lib/pdfbook.py)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import pdfbook
from pdfbook import Book, EMAIL, BOOK, MUTED
from reportlab.lib.pagesizes import A4
pdfbook.NAME = 'Zero-Based Budget Spreadsheet by Paycheck'
b = Book(os.path.join(HERE, '..', 'out', 'README.pdf'), A4)
b.new_page(title='README: start here')
b.text('Thank you for buying the Zero-Based Budget Spreadsheet by Paycheck from Way of Wealth Studio. It helps you give every dollar, pound or euro of your '
       'income a job, one paycheck at a time, until LEFT TO ASSIGN shows exactly 0. Weekly, every 2 weeks, twice a month or monthly pay. '
       'Any currency, anywhere in the world.', 10.5)
b.h2("What's in your download")
for t in ['Zero-Based Budget by Paycheck - BLANK (start here).xlsx: the one you fill in with your own numbers.',
          'Zero-Based Budget by Paycheck - EXAMPLE (filled in).xlsx: a finished year for a made-up person, Alex, paid every 2 weeks, so you can see '
          'every tab and chart working. Look, then open the BLANK file.',
          'This README.']:
    b.text('•  ' + t, 9.8, gap=3)
b.y -= 6; b.h2('Set up in 5 steps (also on the Start Here tab)')
for i, t in enumerate(['Settings: pick your currency symbol and how often you are paid. Type one payday date and your usual take-home pay. '
                       'Every payday of the year appears by itself.',
                       'Settings, lower down: rename categories or add new ones in the spare rows (already wired in), put each in a group (Bills, Everyday, Sinking funds, '
                       'Savings, Debt), type a monthly target and, for bills, the day it is due. To remove a category, clear its row: the Paycheck Plan keeps the row '
                       'in place and shows "Category cleared: amounts still here" until you delete any amounts typed in it.',
                       'Paycheck Plan: on each payday, go to that month, type the real take-home pay if it differs, and give every dollar (or pound, or euro) a job down '
                       "that paycheck's column until LEFT TO ASSIGN shows 0 and the card turns green.",
                       'Transactions: log each spend and bill (date, what, category, amount). The group, month and paycheck fill in for you. '
                       'The Bill Calendar shows every bill on its day and which paycheck pays it.',
                       'Once a month, open the Monthly Money Check-in: read your month in plain words and answer 5 short questions.'], 1):
    b.text(f'{i}.  ' + t, 9.8, gap=3)
b.y -= 6; b.h2('Open it in Google Sheets (free)')
for t in ['Go to drive.google.com, click New > File upload, and upload the BLANK .xlsx file.',
          'Open it, then choose File > Save as Google Sheets. Work in the Google Sheets copy.',
          'Move between tabs with the tab bar along the bottom of the screen (links between tabs do not carry over to Sheets).',
          'Google Sheets does not keep Excel\'s sheet locks. To protect the formulas: Data > Protect sheets and ranges > Add a sheet or range > Sheet, tick '
          '"Except certain cells" and add the yellow input cells, then choose "Show a warning when editing this range". Repeat for each tab you use.']:
    b.text('•  ' + t, 9.8, gap=3)
b.y -= 6; b.h2('Open it in Excel')
b.text('Double-click the BLANK file. Works in Excel 2016 or newer: no Microsoft 365 needed, no macros, no add-ins. Pale yellow boxes are for typing; '
       'white boxes work themselves out and are locked so nothing breaks (Review > Unprotect Sheet, no password).', 9.8)
b.footer()
b.new_page(title='Good to know')
for t in ['Zero-based budgeting: income minus everything you assign = 0. That does not mean spending it all. Savings, paying off debt and '
          'sinking funds are jobs too. A little left over? Give it a job (your emergency fund is a good home). Over-assigned? Take it from a want.',
          'Paychecks: the plan gives each month a column per paycheck (P1 to P5). Biweekly pay gives some months a third paycheck: the plan shows it '
          'automatically. Grey columns mean no paycheck that month.',
          'Bills due before your first payday of the month (like rent on the 1st) are best set aside from the last paycheck of the month before. '
          'The Bill Calendar checks this for you.',
          'Sinking funds: money set aside a little each paycheck for costs you know are coming (gifts, car repairs, a holiday). Link each fund to its category.',
          'Any Excel language: amounts written into cards and sentences use your computer\'s own separators (1,234 or 1.234). Month and weekday names in the file are in English.',
          'General information, not financial advice. For personal use only. Please do not share or resell the files.']:
    b.text('•  ' + t, 9.8, gap=3)
b.y -= 6; b.h2('Questions and help')
b.text('Email ' + EMAIL + ' and Joel will help.', 9.8)
b.text('Want help with your cash flow? Book a free Cash Flow Session: ' + BOOK, 9.8)
b.c.linkURL(BOOK, (b.M, b.y - 4, b.W - b.M, b.y + 30), relative=0)
b.footer(); b.c.save()
print('saved README.pdf')
