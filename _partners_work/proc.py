import sys, os, json, subprocess, shutil
from PIL import Image
import numpy as np
MAN='/tmp/plogos2/manifest.json'
def load():
    return json.load(open(MAN)) if os.path.exists(MAN) else {}
def save(m): json.dump(m, open(MAN,'w'), ensure_ascii=False, indent=1)
def trim_raster(im):
    from PIL import ImageChops
    im=im.convert('RGBA')
    if max(im.size)>2400: im.thumbnail((2400,2400), Image.LANCZOS)
    flat=Image.new('RGB', im.size, (255,255,255)); flat.paste(im, mask=im.split()[3])
    diff=ImageChops.difference(flat, Image.new('RGB', im.size, (255,255,255))).convert('L').point(lambda p: 255 if p>14 else 0)
    box=diff.getbbox()
    if not box: return im
    pad=4
    return im.crop((max(0,box[0]-pad),max(0,box[1]-pad),min(im.width,box[2]+pad),min(im.height,box[3]+pad)))
def process(src, key, name, section, idx, maxh=240, maxw=900, keep_svg=True):
    os.makedirs('/tmp/plogos2/out', exist_ok=True)
    ext=os.path.splitext(src)[1].lower()
    m=load()
    if ext=='.svg' and keep_svg:
        dst=f'/tmp/plogos2/out/{key}.svg'; shutil.copy(src,dst)
    else:
        if ext in ('.ai','.pdf','.bin','.eps'):
            png=f'/tmp/plogos2/{key}-raw'
            subprocess.run(['pdftoppm','-png','-r','300','-singlefile','-cropbox',src,png],check=True)
            im=Image.open(png+'.png')
        else:
            im=Image.open(src)
        im=trim_raster(im)
        s=min(1.0, maxh/im.height, maxw/im.width)
        if s<1: im=im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))), Image.LANCZOS)
        dst=f'/tmp/plogos2/out/{key}.png'; im.save(dst, optimize=True)
    m[key]={'section':section,'idx':idx,'name':name,'file':os.path.basename(dst),'src':os.path.basename(src)}
    save(m); return dst
if __name__=='__main__':
    print(process(*sys.argv[1:6]))
