"""Generate the five archival backplates, the diffusion target and early diagram inserts."""
import cairo,math,random
from pathlib import Path
path=Path(__file__).parent/"ai_history/images"
path.mkdir(parents=True,exist_ok=True)
rng=random.Random(42)
def canvas(w,h):
    global c,s
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h)
    c=cairo.Context(s)
    c.set_source_rgb(.022,.019,.015); c.paint()
def box(x,y,w,h,v,stroke=0):
    c.set_source_rgb(v,v,v);c.rectangle(x,y,w,h)
    if stroke:c.set_line_width(stroke);c.stroke()
    else:c.fill()
def arc(x,y,r,v,w=0):
    c.set_source_rgb(v,v,v);c.arc(x,y,r,0,math.tau)
    if w:c.set_line_width(w);c.stroke()
    else:c.fill()
def write(n):s.write_to_png(str(path/(n+".png")))
def label(t,x,y,size,v=0.95,face="Liberation Serif"):
    c.select_font_face(face); c.set_font_size(size)
    c.set_source_rgb(v,v,v);c.move_to(x-c.text_extents(t).x_advance/2,y);c.show_text(t)
for era in range(5):
    canvas(1080,1920)
    c.translate(540,930);c.rotate([-.1,.075,-.045,-.54,.12][era])
    c.transform(cairo.Matrix(1,0.12 if era%2 else -.09,0,1,0,0))
    c.translate(-540,-930)
    for j in range(-2,6):
        x=310*j
        if era in (2,4,0):
            box(x,-50,280,2090,.25,10)
            for y in range(-180,2150,[176,78,112,120,64][era]):
                box(x+14,y,250, [158,56,98,110,54][era],rng.uniform(.18,.45),4)
                for k in range(11):
                    arc(x+34+20*k,y+14,4,rng.choice((.1,.45,.75,1)))
                if not era:
                    for k in range(4):
                        arc(x+46+k*62,y+75,25,.36,4)
                        arc(x+46+k*62,y+75,8,.75)
                    for k in range(15):
                        c.set_source_rgb(.5,.5,.5); c.set_line_width(2.5)
                        c.move_to(x+40+k*14,y+106);c.rel_curve_to(-20,50,-50,100,40,138);c.stroke()
                else:
                    for k in range(24):box(x+30+k*9,y+25,3,22,rng.uniform(.18,.66))
        elif era==1:
            for y in range(-80+j*35,2200,365):
                box(x,y,500,320,.25,14);box(x+27,y+26,439,228,.45,5)
                for k in range(14):
                    for n in range(rng.randint(1,8)):box(x+52+n*49,y+44+k*13,rng.randint(5,46),5,rng.uniform(.1,.75))
                for k in range(19):box(x+23+k*25,y+270,19,29,.42)
        else:
            for y in range(-220,2250,300):
                for k in range(22):
                    for d in [0,1]:
                        c.save(); c.translate(x+145,y+145); c.rotate(d*math.pi*.5)
                        box(-100+k*10,-157,3,320,rng.uniform(.25,.6)); c.restore()
                box(x+32,y+32,222,222,.07);box(x+32,y+32,222,222,.58,3)
                box(x+64,y+64,158,158,.15);box(x+64,y+64,158,158,.7,3)
                for k in range(3):box(x+82,y+108+k*21,112-10*k,8,.35)
    write('plate'+str(era))
canvas(256,256)
arc(128,128,96,.2)
for i in range(34):
    c.save(); c.translate(128,128);c.rotate(math.tau*i/34)
    c.scale(1,.32);arc(40,0,72,.9,3.0); c.restore()
arc(128,128,16,.93); write('rosette')
# Historical schematics. Unlike a facsimile these show only the circuit or definition.
for tag,year,lines in [
('neuron_p1','1943',["A LOGICAL CALCULUS","OF THE IDEAS IMMANENT","IN NERVOUS ACTIVITY","McCulloch & Pitts"]),
('vonneumann_lanl','1945',["FIRST DRAFT","OF A REPORT","ON THE EDVAC","John von Neumann"]),
('dartmouth_p1','1955',["DARTMOUTH","SUMMER RESEARCH PROJECT","ON ARTIFICIAL INTELLIGENCE","McCarthy et al."]),
('mark1_perceptron_fig2','1958',["THE PERCEPTRON","A PROBABILISTIC MODEL","FOR INFORMATION STORAGE","Frank Rosenblatt"]),
('eliza_doctor','1966',["ELIZA","A COMPUTER PROGRAM","FOR NATURAL LANGUAGE","Joseph Weizenbaum"]),
('backprop_p1','1986',["LEARNING","REPRESENTATIONS BY","BACK-PROPAGATING ERRORS","Rumelhart, Hinton & Williams"]),
('lenet5_fig','1998',["GRADIENT-BASED","LEARNING APPLIED TO","DOCUMENT RECOGNITION","LeCun et al."]),
('dl2006_p1','2006',["A FAST","LEARNING ALGORITHM FOR","DEEP BELIEF NETS","Hinton et al."]),
('imagenet_p1','2009',["IMAGENET","A LARGE-SCALE HIERARCHICAL","IMAGE DATABASE","Deng et al."]),
('agz_p1','2017',["MASTERING","THE GAME OF GO WITHOUT","HUMAN KNOWLEDGE","Silver et al."])]:
    canvas(680,710);box(0,0,680,710,.91);box(20,20,640,670,.15,2);box(30,30,620,650,.3,1)
    label(year,340,118,62,.1)
    box(90,157,500,2,.1)
    for k,line in enumerate(lines):
        label(line,340,233+k*54+(25 if k==3 else 0),31 if k else 40,.08)
    for i in range(3):
        for j in range(5):
            for k in range(3):
                c.move_to(140+i*200,494+62*k);c.line_to(140+j*100,559); c.set_source_rgba(.12,.12,.12,.34); c.set_line_width(1);c.stroke()
    for i in range(5):arc(140+i*100,559,6,.08)
    for i in range(3):arc(140+i*200,494,7,.15);arc(140+i*200,618,7,.15)
    write(tag)
