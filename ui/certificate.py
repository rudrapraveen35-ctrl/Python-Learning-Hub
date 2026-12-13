from config import CERT_DIR
from modules.registry import ALL_MODULES, get_module
import database as db

def eligible(uid,mid):
    return db.is_module_eligible(uid,mid) if mid else all(db.is_module_eligible(uid,m['id']) for m in ALL_MODULES)

def issue(user,mid):
    from PIL import Image, ImageDraw, ImageFont
    uid=user['id']
    if not eligible(uid,mid): raise ValueError('Complete all required topics and score at least 70% first.')
    CERT_DIR.mkdir(parents=True,exist_ok=True)
    path=CERT_DIR / ('user%d_module%d.png'%(uid,mid))
    with db.connection() as c:
        row=c.execute('SELECT file_path FROM certificates WHERE user_id=? AND module_id=?',(uid,mid)).fetchone()
        if row and path.exists(): return path,'already_issued'
        image=Image.new('RGB',(1400,900),'#fffaf0'); d=ImageDraw.Draw(image)
        d.rectangle((25,25,1375,875),outline='#172b48',width=9); d.rectangle((45,45,1355,855),outline='#c29a42',width=3)
        def center(text,y,size,color):
            try: font=ImageFont.truetype('DejaVuSans.ttf',size)
            except OSError:
                try: font=ImageFont.truetype('arial.ttf',size)
                except OSError: font=ImageFont.load_default()
            d.text((700,y),text,font=font,fill=color,anchor='mm')
        center('PYTHON LEARNING HUB',140,48,'#172b48'); center('Certificate of Completion',250,62,'#172b48'); center('This certifies that',365,32,'#475569'); center(user['username'],455,52,'#172b48'); center('has successfully completed',550,32,'#475569'); center(get_module(mid)['title'] if mid else 'The Complete Python Course',630,40,'#172b48'); center('Issued on '+db.now_iso()[:10],760,28,'#475569')
        image.save(path)
        c.execute('INSERT OR IGNORE INTO certificates(user_id,module_id,certificate_type,file_path,issued_at) VALUES(?,?,?,?,?)',(uid,mid,'module' if mid else 'final',str(path),db.now_iso()))
    return path,'issued'
