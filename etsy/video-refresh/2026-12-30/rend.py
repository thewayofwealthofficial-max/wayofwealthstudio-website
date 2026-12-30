# Render one sheet area of a real workbook (openpyxl copy) through LibreOffice, so formulas recalc.
# hide_cols: columns hidden for a zoomed view (the cells shown are the real file). mark: cells to box;
# a second render fills them magenta to find their pixel box, then the normal render is cropped the same way.
import openpyxl, subprocess, os, glob, tempfile, shutil, copy, numpy as np
from openpyxl.styles import PatternFill
from openpyxl.utils import range_boundaries, get_column_letter
from PIL import Image, ImageChops
def _raw(wb, sheet, area, dpi, hide_cols=()):
    for s in wb.sheetnames: wb[s].sheet_state = 'visible' if s==sheet else 'hidden'
    ws=wb[sheet]; ws.page_setup.orientation='landscape'
    ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=1; ws.sheet_properties.pageSetUpPr.fitToPage=True
    ws.print_area=area; ws.print_options.gridLines=False
    for m in ('left','right','top','bottom'): setattr(ws.page_margins,m,0.1)
    if hide_cols:   # split grouped column ranges into single columns first, so only the named ones hide
        from openpyxl.worksheet.dimensions import ColumnDimension
        from openpyxl.utils import column_index_from_string as ci
        dims={}
        for k,dm in list(ws.column_dimensions.items()):
            for i in range(dm.min or ci(k), (dm.max or ci(k))+1): dims[i]=dm.width
        for i,w in dims.items():
            L=get_column_letter(i); ws.column_dimensions[L]=ColumnDimension(ws,index=L,width=w,customWidth=True)
        for c in hide_cols: ws.column_dimensions[c].hidden=True
    wb.active=wb.sheetnames.index(sheet)
    d=tempfile.mkdtemp(); f=d+'/r.xlsx'; wb.save(f)
    subprocess.run(['soffice','--headless','--convert-to','pdf','--outdir',d,f],capture_output=True,check=True)
    subprocess.run(['pdftoppm','-r',str(dpi),'-png','-f','1','-l','1',d+'/r.pdf',d+'/p'],check=True)
    im=Image.open(glob.glob(d+'/p*.png')[0]).convert('RGB'); shutil.rmtree(d); return im
def render(path, sheet, area, dpi=300, hide_cols=(), mark=None, edit=None):
    """edit(wb) types the stage's entries. Returns (image, box or None)."""
    wb=openpyxl.load_workbook(path); edit and edit(wb)
    im=_raw(wb,sheet,area,dpi,hide_cols)
    bb=ImageChops.difference(im,Image.new('RGB',im.size,(255,255,255))).getbbox()
    crop=(max(0,bb[0]-10),max(0,bb[1]-10),min(im.width,bb[2]+10),min(im.height,bb[3]+10))
    box=None
    if mark:
        wb=openpyxl.load_workbook(path); edit and edit(wb); ws=wb[sheet]
        c0,r0,c1,r1=range_boundaries(mark)
        for r in range(r0,r1+1):
            for c in range(c0,c1+1):
                cell=ws.cell(r,c); cell.fill=PatternFill('solid',fgColor='FF00FF')
        m=np.asarray(_raw(wb,sheet,area,dpi,hide_cols).crop(crop)).astype(int)
        mk=(m[...,0]>230)&(m[...,1]<40)&(m[...,2]>230); ys,xs=np.where(mk)
        box=(xs.min(),ys.min(),xs.max(),ys.max()) if len(xs) else None
    return im.crop(crop), box
