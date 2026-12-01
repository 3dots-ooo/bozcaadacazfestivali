import json, sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont
m=json.load(open('/tmp/plogos2/manifest.json'))
keys=sorted(m)
if len(sys.argv)>1: keys=[k for k in keys if any(k.startswith(p) for p in sys.argv[1:])]
tiles=[]
for k in keys:
    f='/tmp/plogos2/out/'+m[k]['file']
    if f.endswith('.svg'):
        png='/tmp/plogos2/svgprev-'+k+'.png'
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b=p.chromium.launch(); pg=b.new_page(viewport={'width':400,'height':200})
            import base64; data=base64.b64encode(open(f,'rb').read()).decode(); pg.set_content(f"<html><body style='margin:0;background:#fff;display:flex;align-items:center;justify-content:center;width:400px;height:200px'><img src='data:image/svg+xml;base64,{data}' style='max-width:380px;max-height:180px;width:380px'></body></html>")
            pg.wait_for_timeout(200); pg.screenshot(path=png); b.close()
        t=Image.open(png)
    else:
        t=Image.open(f).convert('RGBA'); bg=Image.new('RGB',t.size,'white'); bg.paste(t,mask=t.split()[3]); t=bg
    tiles.append((k,t))
cw,ch=230,130; cols=6; rows=(len(tiles)+cols-1)//cols
sheet=Image.new('RGB',(cols*cw,max(1,rows)*ch),(225,225,225)); d=ImageDraw.Draw(sheet)
for i,(k,t) in enumerate(tiles):
    x=(i%cols)*cw; y=(i//cols)*ch; tt=t.copy(); tt.thumbnail((cw-20,ch-34))
    sheet.paste(Image.new('RGB',(cw-8,ch-8),'white'),(x+4,y+4)); sheet.paste(tt,(x+(cw-tt.width)//2,y+10)); d.text((x+8,y+ch-22),k[:30],fill=(200,0,0))
sheet.save('/tmp/plogos2/sheet.png'); print(sheet.size, len(tiles))
