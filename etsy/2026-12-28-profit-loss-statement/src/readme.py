"""README.pdf for the 50/30/20 Budget Spreadsheet download (house look via etsy/lib/pdfbook.py)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import pdfbook
from pdfbook import Book, EMAIL, BOOK, MUTED
from reportlab.lib.pagesizes import A4
pdfbook.NAME = 'Profit and Loss Statement Spreadsheet'
b = Book(os.path.join(HERE, '..', 'out', 'README.pdf'), A4)
b.new_page(title='README: start here')
b.text('Thank you for buying the Profit and Loss Statement Spreadsheet from Way of Wealth Studio. Log your sales and costs once, and it writes '
       'a proper profit and loss statement for any month, quarter, the year to date or the full year: revenue, cost of sales, gross profit, '
       'running costs, operating profit, profit before tax, a tax set-aside and net profit, with margins. Any currency, any small business.', 10.5)
b.h2("What's in your download")
for t in ['Profit and Loss Statement Spreadsheet - BLANK (start here).xlsx: the one you fill in with your own numbers.',
          'Profit and Loss Statement Spreadsheet - EXAMPLE (filled in).xlsx: a finished year for a made-up candle business, so you can see every tab '
          'and chart working. Look, then open the BLANK file.',
          'This README.']:
    b.text('•  ' + t, 9.8, gap=3)
b.y -= 6; b.h2('Set up in 5 steps (also on the Start Here tab)')
for i, t in enumerate(['Settings: type your business name, the year, your currency symbol, a rough % to set aside for tax and (optional) a profit goal.',
                       'Settings, lower down: rename, add or delete categories and pick the P&L line for each. Type last year\'s totals if you have them.',
                       'Transactions: log every sale and every cost (date, what, category, amount as a positive number). Any order. The P&L line and month fill in.',
                       'P&L Statement: pick a period. It prints on one page, with % of revenue and the period before (or last year).',
                       'Dashboard for the big picture; once a month, the Monthly Money Check-in: your month in plain words and 5 short questions.'], 1):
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
for t in ['Revenue = money from sales. Cost of sales = what each sale costs you to make and send (materials, packaging, postage, selling fees). '
          'Gross profit = revenue minus cost of sales. Operating expenses = running costs (rent, software, ads, insurance). '
          'Operating profit = gross profit minus running costs. Other income and other expenses are not from trading (interest, grants, loan interest).',
          'Tax to set aside is a rough % of profit before tax that you choose. It is not a tax calculation: real tax depends on where you live and your situation. '
          'Ask your accountant or tax office.',
          'This is a simple cash-style P&L from your own records, made for sole traders, freelancers and small shops. It is not a replacement for accounts '
          'prepared by an accountant.',
          'Any Excel language: amounts written into sentences use your computer\'s own separators (1,234 or 1.234). Month names in the file are in English.',
          'General information, not financial or tax advice. For your own business use only. Please do not share or resell the files.']:
    b.text('•  ' + t, 9.8, gap=3)
b.y -= 6; b.h2('Questions and help')
b.text('Email ' + EMAIL + ' and Joel will help.', 9.8)
b.text('Want help with your cash flow? Book a free Cash Flow Session: ' + BOOK, 9.8)
b.c.linkURL(BOOK, (b.M, b.y - 4, b.W - b.M, b.y + 30), relative=0)
b.footer(); b.c.save()
print('saved README.pdf')
