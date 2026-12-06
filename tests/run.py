import sys, pathlib, tempfile, hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from engine import *
base='Vendor: Acme Supplies\nInvoice Number: A-101\nInvoice Date: 2026-11-01\nDue Date: 2026-12-01\nCurrency: GBP\nItem: Paper | 2 | 10 | 20\nSubtotal: 20\nTax: 4\nTotal: 24'
cases=[('clean',base),('duplicate',base),('wrong total',base.replace('Total: 24','Total: 25')),('missing number',base.replace('Invoice Number: A-101\n','')),('messy layout',base.replace('Vendor:','Supplier').replace('Item:','Product:')),('scan',base.replace('A-101','A-102'))]
from PIL import ImageDraw, ImageFont
with tempfile.TemporaryDirectory() as tmp:
    db=tmp+'/test.db'
    for name,txt in cases:
        if name=='scan':
            im=Image.new('RGB',(1000,600),'white'); ImageDraw.Draw(im).multiline_text((30,30),txt,fill='black',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)); p=pathlib.Path(__file__).parent/(name+'.png'); im.save(p)
        else:
            p=pathlib.Path(__file__).parent/(name+'.pdf'); doc=fitz.open(); page=doc.new_page(); page.insert_text((50,50),txt,fontsize=12); doc.save(p); doc.close()
        data=p.read_bytes(); digest=hashlib.sha256(data).hexdigest(); d=extract(read_invoice(data,p.name)); issues=validate(d,digest,db)
        print(name,':', '; '.join(issues) or 'PASS', '|',json.dumps(d))
        if name=='clean': approve(d,digest,db)
        assert bool(issues)==(name not in ('clean','scan')),name
