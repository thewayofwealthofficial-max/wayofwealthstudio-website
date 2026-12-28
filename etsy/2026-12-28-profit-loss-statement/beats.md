# Profit and Loss Statement Spreadsheet: how it beats the benchmark (full rework of 4496773955, 28 Dec 2026)

Why this product: the old listing (Self Employed Profit Loss Spreadsheet, live about 8 months, 8 views, 0 sales) did the same job as our hero
Self Employed Income Spreadsheet (4467642534, which already has "Profit Loss Planner" in its title): a clone (17 Nov fix 3). The rework turns it into a
different product for a different job: a formal P&L STATEMENT (income statement) for any small business, for any period, printable for an accountant,
lender or landlord. The hero tracks income and quarterly tax; this one writes the statement.

Demand (RankHero, Global, 28 Dec, web searches / Etsy listings): "profit and loss statement" 60,500 / 1,468; "income statement" 135,000 / 1,057;
"p and l template" 12,100 / 2,849; "financial statement" 165,000 / 2,139; "profit margin" 49,500 / 554. Method-named term with demand far above supply (17 Nov evening rule 2).

## Benchmark (the top seller of this product type that could be verified)
TheCalmLifeReset "Profit and Loss Template Google Sheets: P and L Statement, Annual Profit Calculator..." https://www.etsy.com/listing/1807391411
47 listing reviews (4.8), Star Seller, 9.1k shop sales, "200+ reviews" sticker on its cover; $3.46 sale (was $5.77). 10 photos + a 15 s video (video would not load).
Its 10 photo slots (images opened 28 Dec): 1 cover, laptop with the monthly overview, "Google Sheets | 6 tabs | small businesses" · 2 the 6 tabs listed beside a monitor ·
3 who it is for (Etsy, Amazon, Shopify, TikTok sellers) + 6 ticks · 4 setup tab · 5 income log · 6 expense log · 7 monthly overview · 8 annual overview ·
9 use on any device · 10 3 easy steps (purchase, access, track).
Its features (listing text): setup tab (currency, start date, income and expense categories, annual and monthly profit goals), income log, expense log,
monthly overview dashboard (income, expenses, profit, margin, goal, expenses by category), annual overview, custom-period overview, step-by-step instructions.
Google Sheets ONLY ("not compatible with Excel"); formulas not locked (the page warns not to edit formula cells). No low-star reviews visible (4 shown, all 5 stars).
Note: the two biggest search cards (1838637004, ~1.1k reviews; 1479098615, 3.4k reviews) are recorded from the Etsy search page (cached 12 Oct 2026); their listing pages could not be opened this run (permission prompt unanswered in an unattended run), so only their titles, prices and review counts are known. The search card for "Profit and Loss Statement Excel Template ... Monthly Quarterly Annual" (1838637004) showed about 1.1k reviews, but its page could not be opened this run (2 tries), so it is not used as the benchmark.

## Competitor check (top 3)
| Listing | What it has | Photos / video | Price seen | Proof | Gap we fill |
|---|---|---|---|---|---|
| TheCalmLifeReset P&L template (1807391411, BENCHMARK) | setup, income log, expense log, monthly and annual overview dashboards, custom period | 10 photos + video | $3.46 sale | 47 reviews, Star Seller, 9.1k shop sales | Sheets only; income minus expenses (no cost of sales, gross or operating profit); no comparison; no printable statement; no tax set-aside; formulas unlocked |
| ThaleDigital "Small Business Profit and Loss Template - Excel & Google Sheets / Income Statement" (1878813500) | one editable statement, 8 colour themes, currency picker, A4 + US Letter | 6 photos + video | $1.99 | 25 reviews (5.0), 1.5k shop sales | you type the totals yourself: no transaction log, months, quarters, charts or comparison |
| "Profit and Loss Statement Excel Template – Monthly Quarterly Annual Tracker" (1838637004) | monthly, quarterly, annual (from its title) | not read | $8.33 sale | ~1.1k reviews on the search card (Oct 2026, unverified) | page could not be read |
| "Profit and Loss Easy Bookkeeping Template & Business Spreadsheet with Income and Expense Tracker / Tax Planner and Client Tracker" (1479098615) | bookkeeping suite with a P&L, income and expense tracker, tax planner, client tracker (from its title) | not read | $14.59 sale (was $29.18) | 3.4k reviews on the Etsy search card (Oct 2026) | a bookkeeping bundle, not a P&L statement; ours is the dedicated statement at about half the price |

## 7 ways ours beats the benchmark (TheCalmLifeReset 1807391411)
1. **Excel AND Google Sheets.** The benchmark says it is not compatible with Excel. Ours: Excel 2016+ (no Microsoft 365) and free Google Sheets, tested by a real Drive conversion (0 errors, 6 charts, 6 dropdowns kept).
2. **A real P&L statement, not just income minus expenses.** Cost of sales and running costs are kept apart, so you see gross profit, operating profit, profit before tax and net profit, each with a margin and % of revenue on every line. The benchmark's overview shows income, expenses and profit.
3. **Comparison built in.** Every statement compares with the period before (Mar vs Feb, Q4 vs Q3) or, for the full year, with last year's totals, with the change and margin points. The benchmark has no comparison.
4. **A printable one-page statement** with business name, period and "prepared by", for an accountant, lender or landlord. The benchmark has dashboards only.
5. **Tax set-aside on every statement** (your own %), and a "where each sale went" split showing cost of sales, running costs, tax and the profit you keep.
6. **Locked formulas** with yellow input cells (Excel: Review > Unprotect Sheet, no password), plus a filled EXAMPLE year and a BLANK file. The benchmark's formulas are unlocked and its page warns buyers not to edit them.
7. **Monthly Money Check-in:** one cell writes the business month in plain words, plus 5 reflection questions for small-business owners. Works with no AI.
Where the benchmark is still ahead: reviews and badges, monthly profit goals per month, colour variants, lower price. Our photos follow its slot jobs (cover, tabs list, logs, overviews, any device) and add a "who it is for" line on slot 10.

## Checks
- Recalc: EXAMPLE 0 errors / 5,171 formulas; BLANK 0 errors / 5,171 formulas.
- Sheets proxy (review/sheets_check.txt): 0 shapes, 0 data bars, 0 icon sets, no macros, 6 charts; no functions missing from Excel 2016 or Sheets; SPARKLINE only inside IFERROR with a REPT fallback. LibreOffice round trip: 0 errors, 0 of 39 key figures changed, 6 dropdowns kept.
- Hand check in plain Python from the raw transactions: full year, January, December and Q4 revenue, gross profit and net profit all match the sheet to the cent.
- Period picker tested: March (vs Feb), Q4 (vs Q3), year to date (no comparison), January (no comparison): 0 errors.
- Photos: 10 at 2000x2000, 0 pure-green and 0 near-green pixels, real 600-dpi renders on every screen, 0 Gemini images (etsy/lib/scenes reused).
- Video: 13.3 s, 1080x1080, silent, 0.57 MB: a wholesale sale typed on 28 Dec (date and what, category, P&L line fills in as Revenue, amount typed 1 > 13 > 135 > 1,350), its packaging cost logged, the statement's wholesale line and total revenue update, net profit moves from $16,589 to $17,501, then the dashboard cards. Cover 0.8 s at each end. Statement and table text 28-37 px cap height in steady frames.
- Google Sheets: real Drive upload with conversion, exported back: 4,623 cells compared, 0 errors, only the 5 SPARKLINE bars differ (Sheets draws real bars), 6 charts (Revenue vs costs keeps both series), 6 dropdowns.
