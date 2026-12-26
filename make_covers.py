"""Generate lightweight, original editorial cover photographs-free graphics.
Requires Pillow only when preparing new cover assets."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json, math, textwrap
root=Path(__file__).resolve().parent
folder=root/'covers'; folder.mkdir(exist_ok=True)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(n,strong=False): return ImageFont.truetype(bold if strong else font,n)
palettes={'blue':('#142E4D','#89C5E6'),'green':('#143C34','#B9EBC6'),'violet':('#38264D','#E0C4FA'),'orange':('#543521','#FFD6A2')}
def make(slug,category,title,label,color,idx):
    bg,accent=palettes.get(color,palettes['green'])
    im=Image.new('RGB',(1200,630),bg); d=ImageDraw.Draw(im)
    d.rounded_rectangle((28,28,1172,602),radius=24,outline=accent,width=2)
    d.text((65,57),'TOOLCURRENT  /  JOURNAL',font=F(24,True),fill=accent)
    d.text((65,116),category.upper(),font=F(20),fill=accent)
    # Original subject-inspired diagram motif; decorative, not a product rendering.
    cx,cy=985,330
    for radius in (96,142,190):
        d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),outline=accent,width=2)
    for j in range(6):
        angle=(j*math.pi/3)+(idx*.12); x=cx+142*math.cos(angle); y=cy+142*math.sin(angle)
        d.line((cx,cy,x,y),fill=accent,width=3); d.ellipse((x-9,y-9,x+9,y+9),fill=accent)
    d.rounded_rectangle((cx-73,cy-73,cx+73,cy+73),radius=25,fill=bg,outline=accent,width=5)
    d.text((cx,cy),label,font=F(26,True),fill=accent,anchor='mm')
    lines=textwrap.wrap(title,21); size=60 if len(lines)<4 else 49
    y=210
    for line in lines:
        d.text((65,y),line,font=F(size,True),fill='white'); y+=int(size*1.22)
    d.text((66,555),'PRACTICAL TECHNOLOGY  •  EXPLAINED',font=F(19),fill=accent)
    im.save(folder/(slug+'.jpg'),quality=84,optimize=True,progressive=True)
articles=json.loads((root/'articles.json').read_text())
labels=['6G','Wi-Fi','XR','AI','PQC','EV','DOC','CSV','PLAN','DOC','AI','FREE']
for i,a in enumerate(articles): make(a['slug'],a['category'],a.get('seo_title',a['title']),labels[i%len(labels)],a['color'],i)
make('toolcurrent','Independent technology journal','Make technology work for you','TC','green',0)
im=Image.open(root/'salman-dawt.webp').convert('RGB')
im.thumbnail((640,800),Image.Resampling.LANCZOS)
im.save(root/'salman-dawt-640.webp',quality=82,method=6)
