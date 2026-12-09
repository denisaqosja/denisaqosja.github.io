"""Translate display labels using same-size SVG wrappers, never repaint plot data.

Original lossless PNGs remain intact and embedded byte-for-byte. Rectangles are
limited to title/axis/legend or class-name regions. Dataset IDs, class order,
prediction values, curves, bars, image sizes and aspect ratios are unchanged.
"""
from pathlib import Path
from PIL import Image,ImageFont
from collections import Counter
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
import base64,xml.etree.ElementTree as ET,json

ROOT=Path(__file__).resolve().parents[1]
NS='http://www.w3.org/2000/svg';ET.register_namespace('',NS)
DISPLAY_LABELS={'aufRadarZu':'Towards radar','aufradarZu':'Towards radar','steigen':'Ascending','hover':'Hover','tangential':'Tangential','accelerate':'Transition','steady':'Steady','Climb':'Ascending','Towards':'Towards radar','Accelerate':'Transition','Translational':'Towards radar','Accelerating':'Transition'}
MANIFEST=[]
def elem(parent,tag,**attrs):return ET.SubElement(parent,'{'+NS+'}'+tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})
class Figure:
 def __init__(self,path,title):
  self.path=ROOT/path;self.im=Image.open(self.path).convert('RGB');self.w,self.h=self.im.size;self.regions=[]
  self.svg=ET.Element('{'+NS+'}svg',{'width':str(self.w),'height':str(self.h),'viewBox':f'0 0 {self.w} {self.h}','role':'img'})
  elem(self.svg,'title').text=title
  elem(self.svg,'desc').text='Original scientific image with translated display labels; plotted data and numerical annotations are unchanged.'
  elem(self.svg,'image',width=self.w,height=self.h,href='data:image/png;base64,'+base64.b64encode(self.path.read_bytes()).decode())
 def rect(self,box,bg):
  x,y,w,h=box
  assert x>=0 and y>=0 and x+w<=self.w and y+h<=self.h,(self.path,box)
  if bg=='sample':
   pixels=list(self.im.crop((int(x),int(y),int(x+w),int(y+h))).getdata())
   bg='#%02x%02x%02x'%Counter(pixels).most_common(1)[0][0]
  elem(self.svg,'rect',x=x,y=y,width=w,height=h,fill=bg);self.regions.append(list(box));return bg
 def text(self,x,y,label,size,fill='#111',align='middle',rotate=None,weight=None,max_width=None):
  a={'x':x,'y':y,'font_family':'DejaVu Sans, Arial, sans-serif','font_size':size,'fill':fill,'text_anchor':align,'dominant_baseline':'middle'}
  if rotate:a['transform']=f'rotate({rotate} {x} {y})'
  if weight:a['font_weight']=weight
  if max_width:
   width=ImageFont.truetype('DejaVuSans.ttf',int(size)).getlength(label)+4
   if width>max_width:
    a.update(x=0,y=0,transform=f'translate({x} {y}) rotate({rotate or 0}) scale({max_width/width} 1)')
  elem(self.svg,'text',**a).text=label
 def label(self,box,label,size,bg='white',fill='#111',align='middle',rotate=None,weight=None):
  x,y,w,h=box;self.rect(box,bg)
  self.text(x+w/2 if align=='middle' else x+2,y+h/2,label,size,fill,align,rotate,weight,max_width=(h-4 if rotate else w-4))
 def outlined_heading(self,box,label,size,ink_x,ink_y,fill):
  # Outline the Arial-compatible source typography so browsers need no font file.
  self.rect(box,'white')
  face=ImageFont.truetype('Arimo-Bold.ttf',size)
  font=TTFont(face.path);glyphs=font.getGlyphSet();cmap=font.getBestCmap()
  scale=size/font['head'].unitsPerEm
  layout=[(glyphs[cmap[ord(char)]],face.getlength(label[:i+1])-face.getlength(char)) for i,char in enumerate(label)]
  bounds=BoundsPen(glyphs)
  for glyph,offset in layout:glyph.draw(TransformPen(bounds,(scale,0,0,-scale,offset,0)))
  x0,y0,x1,y1=bounds.bounds
  origin_x=ink_x-x0;baseline=ink_y-(y0+y1)/2
  x,y,w,h=box
  assert x<=ink_x and ink_x+x1-x0<=x+w and y<=baseline+y0 and baseline+y1<=y+h
  pen=SVGPathPen(glyphs)
  for glyph,offset in layout:glyph.draw(TransformPen(pen,(scale,0,0,-scale,origin_x+offset,baseline)))
  group=elem(self.svg,'g',role='img',aria_label=label,data_font_family='Arimo',data_font_size=size,data_font_weight=700)
  elem(group,'title').text=label
  elem(group,'path',d=pen.getCommands(),fill=fill)
 def save(self):
  out=self.path.with_name(self.path.stem+'-en.svg')
  defs=elem(self.svg,'defs');clip=elem(defs,'clipPath',id='translated-label-regions')
  for x,y,w,h in self.regions:elem(clip,'rect',x=x,y=y,width=w,height=h)
  for node in list(self.svg.findall('{'+NS+'}text')):
   index=list(self.svg).index(node);self.svg.remove(node)
   group=ET.Element('{'+NS+'}g',{'clip-path':'url(#translated-label-regions)'})
   group.append(node);self.svg.insert(index,group)
  ET.ElementTree(self.svg).write(out,encoding='unicode',xml_declaration=True)
  MANIFEST.append({'source':str(self.path.relative_to(ROOT)),'display':str(out.relative_to(ROOT)),'size':[self.w,self.h],'label_regions':self.regions})

# Pipeline: vector-origin poster labels. No changes to bars, segment markers or arrows.
f=Figure('assets/figures/methodology/poster-learning-pipeline.png','Multi-task learning pipeline')
f.label((802,295,490,82),'Electric field',66)
f.label((1035,1012,98,36),'Time [s]',30)
f.label((2783,1041,99,36),'Time [s]',30)
f.label((2380,212,615,80),'Spectrograms [1 s]',66)
f.label((5366,300,90,378),'Manoeuvre',74,rotate=-90,weight=600)
f.label((5523,486,386,83),DISPLAY_LABELS['Translational'],66,bg='sample',align='start')
f.label((5523,968,378,80),DISPLAY_LABELS['Accelerating'],66,bg='sample',align='start')
f.save()
# Ground-truth diagram: preserve each original class slot and phase assignment.
f=Figure('assets/figures/spectrograms/tangential-type-and-phase.png','Joint manoeuvre and phase labelling')
f.label((290,0,320,26),'Doppler spectrogram',18,weight=600)
for i in range(10):
 x=65+i*70
 for box,label in [((x+3,318,55,26),'Hover' if i==0 else 'Tang.'),((x+3,373,55,25),'Steady' if i==0 or i>=6 else 'Trans.')]:
  # The short labels fit at the same native size without horizontal compression.
  f.rect(box,'sample')
  f.text(box[0]+box[2]/2,box[1]+box[3]/2,label,14,weight=400)
# Recover the original green (#179C7D) from the native PPT figure, and replace
# only the three flattened group headings with slightly smaller vector outlines.
f.outlined_heading((862,278,168,34),'Two classes',16,868,292,'#179c7d')
f.outlined_heading((862,318,168,33),'Manoeuvre Type',16,868,331,'#000000')
f.outlined_heading((862,364,168,35),'Manoeuvre Phase',16,868,385.5,'#000000')
f.save()
# Spectrogram titles; axes and colour scales are already English.
for suffix in ('a','b'):
 f=Figure(f'assets/figures/spectrograms/stft-resolution-example-{suffix}.png','Towards radar micro-Doppler spectrogram')
 f.label((260,0,690,28),'Segment 13 Spectrogram — Towards radar',16)
 f.save()
# Architecture head labels only. Preserve every tensor shape and layer annotation.
f=Figure('assets/figures/architectures/tcn-report.png','Temporal convolutional network architecture')
f.label((965,72,57,32),'',10,bg='sample')
f.text(993.5,81,'Manoeuvre',9.5,fill='white',max_width=55);f.text(993.5,96,'type',10,fill='white')
f.label((965,185,57,30),'',10,bg='sample')
f.text(993.5,193,'Manoeuvre',9.5,fill='white',max_width=55);f.text(993.5,207,'phase',10,fill='white')
f.save()
f=Figure('assets/figures/architectures/cvt-report.png','Convolutional Vision Transformer architecture')
f.label((945,83,64,28),'',10,bg='sample')
f.text(977,92,'Manoeuvre',10,fill='white',max_width=62);f.text(977,105,'type',10,fill='white')
f.label((945,212,64,29),'',10,bg='sample')
f.text(977,221,'Manoeuvre',10,fill='white',max_width=62);f.text(977,234,'phase',10,fill='white')
f.save()
# Continuous predictions: change text margins and legend words only.
f=Figure('assets/figures/results/continuous-sequence-predictions.png','Continuous flight behaviour predictions')
f.label((500,0,800,43),'Doppler spectrogram and classification',25,bg='black',fill='white')
f.label((0,100,40,340),'Radial velocity [m/s]',23,bg='black',fill='white',rotate=-90)
f.label((20,600,31,230),'Probability',23,bg='black',fill='white',rotate=-90)
f.label((20,968,31,230),'Probability',23,bg='black',fill='white',rotate=-90)
f.label((590,500,630,33),'Manoeuvre classification',22,bg='black',fill='white')
f.label((650,889,510,32),'Phase classification',22,bg='black',fill='white')
f.label((820,1238,200,40),'Time [s]',23,bg='black',fill='white')
for box,label in [((1120,548,117,24),'Towards radar'),((1300,548,65,24),'Hover'),((1428,548,88,24),'Ascending'),((1568,548,95,24),'Tangential'),((1430,935,98,22),'Transition'),((1599,935,63,22),'Steady')]:
 f.label(box,label,17,bg='black',fill='white')
f.save()
# Interactive frames: class names are display-only; source bar order/values persist.
for n in range(39):
 f=Figure(f'assets/figures/results/prediction-frames/{n:02}.png',f'Manoeuvre and phase probabilities at {n} seconds')
 f.rect((0,0,1800,50),'black')
 interval='Start' if n==0 else f'Interval {n-1}–{n} s'
 f.text(500,33,f'Manoeuvre | t = {n} s ({interval})',26,fill='white')
 f.text(1388,33,f'Phase | t = {n} s ({interval})',26,fill='white')
 f.label((0,180,50,570),'Probability [%]',25,bg='black',fill='white',rotate=-90)
 f.label((900,180,50,570),'Probability [%]',25,bg='black',fill='white',rotate=-90)
 f.rect((0,845,1800,55),'black')
 for x,label in zip((205,402,598,795),('Towards radar','Hover','Ascending','Tangential')):f.text(x,869,label,22,fill='white')
 for x,label in zip((1153,1640),('Transition','Steady')):f.text(x,869,label,22,fill='white')
 f.save()
manifest=ROOT/'assets/figures/display-labels-manifest.json'
manifest.write_text(json.dumps({'display_labels':DISPLAY_LABELS,'figures':MANIFEST},indent=2))
print(f'Created {len(MANIFEST)} same-size SVG displays, preserving original PNGs and internal class mappings.')
