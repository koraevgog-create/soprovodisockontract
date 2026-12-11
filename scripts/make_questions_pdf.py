import json,html
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.platypus import BaseDocTemplate,PageTemplate,Frame,Paragraph,Spacer,PageBreak,Flowable,NextPageTemplate
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor,Color
from reportlab.lib.pagesizes import A4
ROOT=Path(__file__).resolve().parents[1]
BANK=json.loads((ROOT/'data/questions.json').read_text());OUT=str(ROOT/'docs/assets/voprosy-sotskontrakt-203.pdf')
for name,file in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
pdfmetrics.registerFontFamily('Regular',normal='Regular',bold='Bold',italic='Regular',boldItalic='Bold')
ink=HexColor('#212321');muted=HexColor('#64675e');red=HexColor('#ee4939');green=HexColor('#345329');paper=HexColor('#f6f4ee');line=HexColor('#deded5')
W,H=A4;M=43;BW=W-2*M
style=lambda name,size,**kw:ParagraphStyle(name,**({'fontName':'Regular','fontSize':size,'leading':size*1.5,'textColor':ink}|kw))
qs=style('question',10.7,fontName='Bold',leading=16)
ans=style('answer',9.5,leading=14)
correct=style('correct',9.5,leading=14,textColor=green)
small=style('small',9,textColor=muted)
body=style('body',10.3,leading=16,textColor=muted)
heading=style('heading',25,fontName='Bold',leading=34,spaceAfter=20)
sec=style('section',22,fontName='Bold',leading=31,spaceAfter=22)
class Card(Flowable):
 def __init__(self,q):super().__init__();self.q=q
 def wrap(self,availWidth,availHeight):
  self.width=availWidth;inner=availWidth-32;q=self.q
  self.title=Paragraph(html.escape(q['q']),qs);self.th=self.title.wrap(inner,1000)[1]
  self.rows=[]
  for i,t in enumerate(q['a']):
   good=i==q['c'];label=chr(1040+i)+'. '
   p=Paragraph(('<b>'+label+'</b>')+html.escape(t)+( '<br/><font size="8"><b>ВЕРНЫЙ ОТВЕТ</b></font>' if good else ''),correct if good else ans)
   h=p.wrap(inner-20,1000)[1]+16;self.rows.append((p,h,good))
  self.height=25+self.th+13+sum(r[1] for r in self.rows)+5*(len(self.rows)-1)+15
  return self.width,self.height
 def draw(self):
  c=self.canv;c.setFillColor(HexColor('#ffffff'));c.setStrokeColor(line);c.setLineWidth(.6);c.roundRect(0,0,self.width,self.height,12,stroke=1,fill=1)
  y=self.height-17;c.setFont('Bold',8);c.setFillColor(red);c.drawString(16,y,f'ВОПРОС {self.q["id"]:03d}');y-=8+self.th;self.title.drawOn(c,16,y);y-=12
  for p,h,good in self.rows:
   y-=h;c.setFillColor(HexColor('#edf4df') if good else HexColor('#f7f8f3'));c.roundRect(16,y,self.width-32,h,7,fill=1,stroke=0);p.drawOn(c,26,y+8);y-=5
class Cover(Flowable):
 def wrap(self,w,h):self.width=w;self.height=700;return w,700
 def draw(self):
  c=self.canv;c.setFont('Bold',13);c.setFillColor(ink);c.drawString(0,675,'ГЕОРГИЙ КОРАЕВ');c.setFont('Regular',8.5);c.setFillColor(muted);c.drawString(0,653,'СОЦКОНТРАКТ  /  СВОЁ ДЕЛО')
  c.setFillColor(red);c.roundRect(0,478,BW,136,18,fill=1,stroke=0);c.setFillColor(HexColor('#ffffff'));c.setFont('Bold',64);c.drawString(24,533,'203');c.setFont('Regular',16);c.drawString(190,557,'вопроса');c.drawString(190,532,'для подготовки')
  p=Paragraph('Больше знаний.<br/>Больше уверенности.',style('covertitle',32,fontName='Bold',leading=43));p.wrap(BW,150);p.drawOn(c,0,350)
  p=Paragraph('Предпринимательство, финансы, налоги,<br/>управление, продажи и деловые навыки.',style('coversub',12,leading=20,textColor=muted));p.wrap(BW,100);p.drawOn(c,0,283)
  y=194
  for x,big,txt in [(0,'13','тематических разделов'),(BW/2,'45','вопросов в одной попытке')]:
   c.setStrokeColor(line);c.line(x,y+47,x+BW/2-20,y+47);c.setFont('Bold',30);c.setFillColor(ink);c.drawString(x,y,big);c.setFont('Regular',9.3);c.setFillColor(muted);c.drawString(x,y-23,txt)
  c.setFillColor(HexColor('#dfedaf'));c.roundRect(0,65,BW,58,12,fill=1,stroke=0);c.setFillColor(green);c.setFont('Bold',10);c.drawString(17,99,'Правильные ответы выделены зелёным');c.setFont('Regular',9);c.drawString(17,81,'Удобно читать, повторять и делать собственные заметки.')
  c.setFont('Regular',8);c.setFillColor(muted);c.drawString(0,15,'Материалы для самостоятельной подготовки  •  Декабрь 2026')
class Doc(BaseDocTemplate):
 def afterFlowable(self,f):
  if getattr(f,'section_key',None):
   self.canv.bookmarkPage(f.section_key);self.canv.addOutlineEntry(f.getPlainText(),f.section_key,0,False);self.notify('TOCEntry',(0,f.getPlainText(),self.page,f.section_key))
def paint(c,d):
 c.saveState();c.setFillColor(paper);c.rect(0,0,W,H,fill=1,stroke=0)
 if d.page>1:
  c.setFillColor(ink);c.setFont('Bold',8.5);c.drawString(M,H-30,'ГК  /  БАНК ВОПРОСОВ');c.setFillColor(muted);c.setFont('Regular',8);c.drawRightString(W-M,H-30,'ПОДГОТОВКА К СОЦКОНТРАКТУ');c.setStrokeColor(line);c.line(M,H-39,W-M,H-39)
  c.setFont('Regular',8);c.drawString(M,25,'Георгий Кораев  •  От идеи до своего дела');c.drawRightString(W-M,25,f'{d.page:02d}')
 c.restoreState()
doc=Doc(OUT,pagesize=A4,leftMargin=M,rightMargin=M,topMargin=55,bottomMargin=48,title='203 вопроса для подготовки к соцконтракту',author='Георгий Кораев')
f=Frame(M,48,BW,H-103,leftPadding=0,rightPadding=0,bottomPadding=0,topPadding=0)
doc.addPageTemplates(PageTemplate(id='main',frames=f,onPage=paint))
story=[Cover(),PageBreak(),Paragraph('Содержание',heading),Paragraph('Выберите раздел: названия и номера страниц в этом списке кликабельны.',body),Spacer(1,20)]
toc=TableOfContents();toc.levelStyles=[style('toc',10.6,leading=17,spaceBefore=10,leftIndent=0,rightIndent=10)];toc.dotsMinLevel=0;story +=[toc,Spacer(1,25),Paragraph('Как пользоваться',style('how',13,fontName='Bold',spaceAfter=9)),Paragraph('Читайте вопрос, выбирайте свой вариант и сверяйтесь с зелёной отметкой. Для тренировки используйте случайную выборку из 45 вопросов. После попытки возвращайтесь к темам, в которых допустили ошибки.',body),Spacer(1,10),Paragraph('Вопросы и правильные ответы перенесены из предоставленного документа. Отметки «+» заменены зелёным выделением. В вопросе № 51 сохранены два варианта ответа, как в исходнике.',small)]
sections=list(dict.fromkeys(q['section'] for q in BANK))
for j,title in enumerate(sections):
 story.append(PageBreak());story.append(Paragraph(f'РАЗДЕЛ {j+1:02d} / {len(sections)}',style('sectlabel',8.5,fontName='Bold',textColor=red,spaceAfter=12)))
 h=Paragraph(html.escape(title),sec);h.section_key=f'section-{j}';story.append(h)
 for q in [q for q in BANK if q['section']==title]:story.extend([Card(q),Spacer(1,12)])
doc.multiBuild(story)
print(OUT)
