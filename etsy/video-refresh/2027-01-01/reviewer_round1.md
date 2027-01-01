# Reviewer round 1 (2027-01-01)

Method: ffprobe; 27 stills Cleaning / 26 Hair (every 0.5 s) plus frames either side of each cut, all viewed at full size; FIXED xlsx filled with the on-screen sample data via openpyxl, recalculated in LibreOffice (-env:UserInstallation=file:///tmp/lo_rev2), values read back; README PDFs grepped.

## Cleaning 4523779828 — overall PASS (nits)
Specs: 13.70 s, 498 KB, 1080x1080 H.264 yuv420p 30 fps, no audio stream.
(a) real product PASS: real LibreOffice renders of the fixed file; date/client/service/amount/method typed row 7; dashboard goes from before to after.
(b) phone-readable PASS: typing cells about 32 px. The 1.3-2.4 s overview is about 16 px (context only).
(c) cut words/ghosting PASS: all hard cuts, no cross-fades. Mid-motion clipping only.
(d) numbers PASS: recalc gives 1,215 -> 1,395; expenses 247.50; net 967.50 -> 1,147.50; jobs 6 -> 7; Deep Clean 210+180=390; services sum to 1,395.
(e) specs PASS  (f) house look PASS (bg #F5EFE6, gold #B5946F, Playfair, footer)  (g) fixed file PASS: 0 errors, blank and filled; README email is joel@wayofwealthcoaching.com.
Fixes:
1. ~2.45-3.0 s zoom-in: "Amount" shows as "An" and "$85"/"$32" are cut at the card's right edge. Crop to the Notes column, or zoom straight to 3 columns.
2. ~4.8-5.4 s pan: leading digits of the dates are clipped ("02/12" shows as "2/12"). Use a hard cut instead of the pan, or pan faster.
3. 11.2-12.4 s: the bottom table row is cut by the card edge. Trim to 8 rows.

## Hair Stylist 4516598852 — FAIL
Specs: 13.00 s, 639 KB, 1080x1080 H.264 30 fps, no audio stream.
(a) PASS  (b) PASS for typing (about 32 px), but 1.3-3.0 s overview is about 8 px and the 9.5-11.7 s chart labels are about 10 px.
(c) FAIL  (d) PASS: Dec 4,175 -> 5,655; Colour annual 14,415 -> 15,895; revenue 57,140 -> 58,620; costs 16,291; Sep-Dec costs 1,317/1,333/1,361/1,425; all match the recalc.
(e) PASS  (f) PASS  (g) PASS: 0 errors blank and filled; README email correct.
Fixes:
1. 1.3-3.0 s: "INCOME LOG" has its "I" cut off at the left edge. At about 2.0 s the subtitle is sliced into fake text ("your busiirns."), and "nuary"/"ANNUAL TOTAL" are cut. Replace with a readable, uncut crop, or drop the wide shot.
2. 2.4-3.3 s and 5.7 s transitions: "ugust", "ANI" and "Vovember" are clipped. Use hard cuts onto clean crops.
3. 9.5-11.7 s: the highlight box covers the "r" of "November". The chart text is too small, so crop to Oct-Dec plus the legend.
4. 7.5 s: "before December's colour" comes after the totals were already shown updated, which is a confusing step backwards. Move the before-dashboard ahead of the typing (about 3 s) or drop it.
5. 3.3-4.6 s: the highlight box overlaps the top of "$670.00". Tighten the box.
6. 6.1-7.5 s: "$58,620.00" sits flush against the card edge. Add right padding.
