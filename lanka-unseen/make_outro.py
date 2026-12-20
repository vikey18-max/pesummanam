"""Lanka Unseen outro: logo + name on brand green, 2.8 s, with a short musical sign-off. -> outro.mp4"""
import subprocess, os, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,DUR=1080,1920,30,2.8
BG=(14,59,58); CREAM=(246,241,228); GOLD=(242,169,59)
def font(w,s): return ImageFont.truetype(f"outfit-{w}.ttf",s)
emb=Image.open("emblem.png").convert("RGBA")
ease=lambda x: 1-(1-min(1,max(0,x)))**3
os.makedirs("outro_f",exist_ok=True)
f1,f2,f3=font(700,84),font(300,84),font(400,38)
d0=ImageDraw.Draw(Image.new("RGB",(10,10)))
wl=d0.textlength("LANKA",font=f1); sp=28; wu=d0.textlength("UNSEEN",font=f2); tw=wl+sp+wu
def layer(alpha,draw_fn):
    L=Image.new("RGBA",(W,H),(0,0,0,0)); draw_fn(ImageDraw.Draw(L),L)
    if alpha<1: L.putalpha(L.getchannel("A").point(lambda v:int(v*alpha)))
    return L
for i in range(int(DUR*FPS)):
    t=i/FPS; img=Image.new("RGBA",(W,H),BG+(255,))
    a=ease(t/0.5); sc=0.90+0.10*a; ew=int(560*sc); eh=int(ew*emb.height/emb.width)
    e=emb.resize((ew,eh),Image.LANCZOS); e.putalpha(e.getchannel("A").point(lambda v:int(v*a)))
    img.alpha_composite(e,((W-ew)//2,760-eh//2))
    b=ease((t-0.3)/0.5); x0=(W-tw)/2; y=980-int(14*(1-b))
    img.alpha_composite(layer(b,lambda d,L:(d.text((x0,y),"LANKA",font=f1,fill=CREAM+(255,)),d.text((x0+wl+sp,y),"UNSEEN",font=f2,fill=GOLD+(255,)))))
    c=ease((t-0.6)/0.5); lw=int(220*c)
    if lw>2: ImageDraw.Draw(img).rounded_rectangle((W/2-lw/2,1108,W/2+lw/2,1112),radius=2,fill=GOLD+(255,))
    g=ease((t-0.9)/0.5)
    img.alpha_composite(layer(g,lambda d,L:d.text((W/2,1160),"Follow for more hidden Sri Lanka",font=f3,fill=CREAM+(255,),anchor="mm")))
    img.convert("RGB").save(f"outro_f/{i:03d}.jpg",quality=95)
sr=44100; n=int(DUR*sr); t=np.arange(n)/sr; a=np.zeros(n)
for fr in (261.63,329.63,392.0,587.33):
    for det in (0.997,1.003): a+=0.05*np.minimum(1,t/0.35)*np.sin(2*np.pi*fr*det*t)
a+=0.04*np.minimum(1,t/0.35)*np.sin(2*np.pi*130.81*t)
for k,fr in enumerate((392.0,523.25,659.25,783.99)):
    s0=int((0.10+0.14*k)*sr); pt=np.arange(n-s0)/sr; a[s0:]+=0.10*np.exp(-pt*3.0)*np.sin(2*np.pi*fr*pt)
a*=np.minimum(1,(DUR-t)/0.9); a=a/np.max(np.abs(a))*0.5
sf.write("outro.wav",np.stack([a,a],1),sr)
subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),"-i","outro_f/%03d.jpg","-i","outro.wav","-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","160k","-shortest","outro.mp4"],check=True)
print("outro ok")
