"""Add English SVG labels to source plots without reconstructing matrix values.

The native PNGs stay unchanged. Heatmap and scale pixels are embedded intact;
number glyphs are enlarged from their original pixel regions, never retyped.
"""
from pathlib import Path
from PIL import Image
import base64
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / 'assets/figures/results/confusion-matrices'
SVG = 'http://www.w3.org/2000/svg'
ET.register_namespace('', SVG)

def element(parent, tag, **attrs):
    return ET.SubElement(parent, '{'+SVG+'}'+tag, {k.replace('_', '-'): str(v) for k,v in attrs.items()})

def text(parent, x, y, value, size=30, **attrs):
    node=element(parent,'text',x=x,y=y,font_family='DejaVu Sans, Arial, sans-serif',font_size=size,fill='#292F2B',**attrs)
    node.text=value
    return node

for model in ('resnet18','tcn','cvt'):
    for task in ('type','phase'):
        source=DIRECTORY/f'{model}-{task}.png'
        image=Image.open(source).convert('RGB')
        width,height=image.size
        assert (width,height)==((1000,900) if task=='type' else (959,900))
        left,right,top,bottom=(181,813,73,764) if task=='type' else (170,800,73,764)
        offset=100 if task=='type' else 111
        labels=['Towards radar','Hover','Ascending','Tangential'] if task=='type' else ['Transition','Steady']
        n=len(labels)
        canvas=ET.Element('{'+SVG+'}svg',{'viewBox':'0 0 1100 1000','width':'1100','height':'1000','role':'img'})
        element(canvas,'title').text=f'{model.upper() if model=="tcn" else "ResNet18" if model=="resnet18" else "CvT"}: manoeuvre {task} confusion matrix'
        element(canvas,'desc').text='Original row-normalised heatmap and numerical glyphs; English class labels. Source colour scales preserved.'
        defs=element(canvas,'defs')
        element(defs,'image',id='source',width=width,height=height,href='data:image/png;base64,'+base64.b64encode(source.read_bytes()).decode())
        element(canvas,'rect',width=1100,height=1000,fill='white')
        element(canvas,'use',href='#source',x=offset,y=0)
        # Clear only original title/label margins, leaving heatmap and scale unchanged.
        element(canvas,'rect',x=0,y=0,width=1100,height=65,fill='white')
        element(canvas,'rect',x=0,y=65,width=left+offset-8,height=bottom-65+10,fill='white')
        element(canvas,'rect',x=0,y=bottom+10,width=1100,height=1000-bottom-10,fill='white')
        # The original vertical colour-bar wording lies to the right of scale ticks.
        element(canvas,'rect',x=1034,y=80,width=66,height=700,fill='white')
        text(canvas,offset+(left+right)/2,36,'Manoeuvre Type' if task=='type' else 'Manoeuvre Phase',size=34,text_anchor='middle',font_weight=600)
        text(canvas,38,(top+bottom)/2,'Ground truth',size=30,text_anchor='middle',transform=f'rotate(-90 38 {(top+bottom)/2})')
        text(canvas,offset+(left+right)/2,970,'Predicted class',size=30,text_anchor='middle')
        text(canvas,1072,420,'Row-normalised proportion',size=26,text_anchor='middle',transform='rotate(-90 1072 420)')
        for i,label in enumerate(labels):
            x=offset+left+(i+.5)*(right-left)/n
            y=top+(i+.5)*(bottom-top)/n
            text(canvas,offset+left-15,y,label,size=30,text_anchor='end',dominant_baseline='middle')
            # Rotate long horizontal-axis labels; use identical treatment for both tasks.
            text(canvas,x+12,bottom+35,label,size=30,text_anchor='end',transform=f'rotate(-35 {x+12} {bottom+35})')
        # Copy each source annotation's glyph pixels at 1.5x within its original cell.
        # This does not read, infer, normalise, round or regenerate any numeric value.
        for row in range(n):
            for col in range(n):
                cx=left+(col+.5)*(right-left)/n
                cy=top+(row+.5)*(bottom-top)/n
                cell_left=left+col*(right-left)/n
                cell_top=top+row*(bottom-top)/n
                rgb=image.getpixel((round(cell_left+12),round(cell_top+12)))
                patch_width,patch_height,scale=80,40,1.5
                x=offset+cx-patch_width*scale/2
                y=cy-patch_height*scale/2
                element(canvas,'rect',x=x,y=y,width=patch_width*scale,height=patch_height*scale,fill='#%02x%02x%02x'%rgb)
                patch=element(canvas,'svg',x=x,y=y,width=patch_width*scale,height=patch_height*scale,viewBox=f'{cx-patch_width/2} {cy-patch_height/2} {patch_width} {patch_height}',overflow='hidden',preserveAspectRatio='none')
                element(patch,'use',href='#source')
        ET.ElementTree(canvas).write(DIRECTORY/f'{model}-{task}.svg',encoding='unicode',xml_declaration=True)
print('Created six labelled SVG wrappers; original raster plots and number glyphs preserved.')
