"""Lanka Unseen reel builder. usage: python3 reel.py spec.json
spec: {out, eq:[contrast,sat], voice, lines:[..], end_sub, segs:[[line, file, ss, share, crop|null, caption, kicker|null], ...]}
crop may contain {D} for the segment duration. Last seg gets the end card."""
import subprocess, json, sys, os, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from kokoro_onnx import Kokoro
HERE=os.path.dirname(os.path.abspath(__file__)); U="/mnt/user-data/uploads/"; W,H=1080,1920
CREAM=(246,241,228,255); GOLD=(242,169,59,255)
# place names: what the voice would say by default -> phonemes checked with the owner's Tamil spelling
SAY={"ˈaɪdɐlɡˌaʃɪnə":"ˈɪdɐlɡɐʃˌɪnə","hˈapjuːtˌeɪl":"hˈʌpʊtɐlˌaɪ","jˈuːdɐwəɹˌɪjə":"ˈʊdɐvˌeɪɹɪjə","wˌɛlɪmˈɑːdə":"vˈɛlɪmɐdə","ɹavˈɑːnə":"ɹˈɑːvɐnə"}
NAMES={"Idalgashinna":"ˈɪdɐlɡɐʃˌɪnə","Haputale":"hˈʌpʊtɐlˌaɪ","Udaweriya":"ˈʊdɐvˌeɪɹɪjə","Welimada":"vˈɛlɪmɐdə","Ravana":"ɹˈɑːvɐnə"}
def font(w,s): return ImageFont.truetype(f"{HERE}/outfit-{w}.ttf",s)
emb=Image.open(f"{HERE}/emblem.png").convert("RGBA")
def grad(img,y0,y1,a1,top=False):
    g=Image.new("L",(1,y1-y0))
    for y in range(y1-y0):
        t=y/(y1-y0); g.putpixel((0,y),int(a1*((1-t) if top else t)**1.3))
    g=g.resize((W,y1-y0)); blk=Image.new("RGBA",(W,y1-y0),(6,30,29,255)); blk.putalpha(g); img.alpha_composite(blk,(0,y0))
def wrap(d,text,f,maxw):
    out=[]; cur=""
    for w in text.split():
        t=(cur+" "+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: out.append(cur); cur=w
    out.append(cur); return out
def overlay(name,caption,kicker=None,end_sub=None,brand=True):
    img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    grad(img,0,360,215,top=True); grad(img,1100,H,200)
    if brand:
        img.alpha_composite(emb.resize((108,60),Image.LANCZOS),(64,150))
        d.text((190,180),"LANKA",font=font(700,34),fill=CREAM,anchor="lm")
        d.text((190+d.textlength("LANKA ",font=font(700,34))+6,180),"UNSEEN",font=font(400,34),fill=GOLD,anchor="lm")
    y=1210
    if kicker:
        f=font(700,30); tw=d.textlength(kicker,font=f)+44
        d.rounded_rectangle((40,y-76,40+tw,y-20),radius=28,fill=GOLD); d.text((62,y-48),kicker,font=f,fill=(20,40,38,255),anchor="lm")
    f=font(700,62); lines=wrap(d,caption,f,W-128-72)
    ph=len(lines)*80+56+(70 if end_sub else 0)
    d.rounded_rectangle((40,y-4,W-40,y-4+ph),radius=30,fill=(6,30,29,190)); yy=y+20
    for ln in lines: d.text((76,yy),ln,font=f,fill=CREAM); yy+=80
    if end_sub: d.text((76,yy+8),end_sub,font=font(400,38),fill=GOLD)
    img.save(name)
def main(specf):
    sp=json.load(open(specf)); wd=os.path.dirname(os.path.abspath(specf)); os.chdir(wd)
    k=Kokoro(f"{HERE}/../hp/voice/kokoro.onnx",f"{HERE}/../hp/voice/voices.bin"); vos=[]
    for t in sp["lines"]:
        ph=k.tokenizer.phonemize(t,"en-gb")
        for a,b in SAY.items(): ph=ph.replace(a,b)
        for nm,ipa in NAMES.items():
            if nm in t and ipa not in ph: raise SystemExit(f"name not fixed: {nm} -> {ph}")
        s,sr0=k.create(ph,voice=sp.get("voice","bf_emma"),speed=1.0,lang="en-gb",is_phonemes=True); idx=np.where(np.abs(s)>0.01)[0]
        vos.append(s[max(0,idx[0]-int(.05*sr0)):idx[-1]+int(.12*sr0)])
    ld=[len(v)/sr0+0.45 for v in vos]; ld[0]+=0.25; ld[-1]+=0.6
    starts=[]; t=0
    for i,d_ in enumerate(ld): starts.append(t+(0.25 if i==0 else 0.2)); t+=d_
    c,sat=sp.get("eq",[1.06,1.12]); S=sp["segs"]; total=0; parts=[]
    for i,(li,f,ss,share,crop,cap,kick) in enumerate(S):
        dur=round(ld[li]*share*30)/30; total+=dur
        overlay(f"ov{i}.png",cap,kick,end_sub=(sp.get("end_sub","Follow Lanka Unseen for more") if sp.get("brand",True) else sp.get("end_sub")) if i==len(S)-1 else None,brand=sp.get("brand",True))
        vf=(crop.replace("{D}",str(dur))+"," if crop else "")+f"scale=1080:1920:flags=lanczos,"+sp.get("post","")+f"eq=contrast={c}:saturation={sat},fps=30,format=yuv420p"
        subprocess.run(["ffmpeg","-y","-loglevel","error","-ss",str(ss),"-t",str(dur),"-i",(f if os.path.isabs(f) else U+f+(".mp4" if os.path.exists(U+f+".mp4") else ".mov")),"-i",f"ov{i}.png","-filter_complex",f"[0:v]{vf}[v];[v][1:v]overlay=0:0[o]","-map","[o]","-an","-c:v","libx264","-preset","medium","-crf","23","-maxrate","9M","-bufsize","18M","-r","30",f"seg{i}.mp4"],check=True)
        parts.append(f"seg{i}.mp4")
    open("list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
    sr=44100; n=int(total*sr); tt_=np.arange(n)/sr; mus=np.zeros(n)
    prog={"a":[(261.63,329.63,392.0),(196.0,246.94,293.66),(220.0,261.63,329.63),(174.61,220.0,261.63)],
          "b":[(220.0,261.63,329.63),(174.61,220.0,261.63),(261.63,329.63,392.0),(196.0,246.94,293.66)],
          "c":[(174.61,220.0,261.63),(261.63,329.63,392.0),(196.0,246.94,293.66),(220.0,261.63,329.63)],
          "d":[(293.66,349.23,440.0),(233.08,293.66,349.23),(174.61,220.0,261.63),(261.63,329.63,392.0)]}[sp.get("music","a")]
    chords=prog*max(2,round(total/11)); cl=total/len(chords)
    for ci,ch in enumerate(chords):
        a=int(ci*cl*sr); b=min(n,int((ci+1)*cl*sr)+int(.5*sr)); tt=np.arange(b-a)/sr
        env=np.minimum(1,tt/0.9)*np.minimum(1,(tt[-1]-tt)/0.5)
        for fr in ch:
            for det in (0.997,1.003): mus[a:b]+=env*0.06*np.sin(2*np.pi*fr*det*tt)
            mus[a:b]+=env*0.04*np.sin(2*np.pi*fr/2*tt)
        notes=[ch[0]*2,ch[2]*2,ch[1]*2,ch[2]*2]; step=cl/4
        for q in range(4):
            s0=a+int(q*step*sr); e0=min(n,s0+int(1.2*sr)); pt=np.arange(e0-s0)/sr
            mus[s0:e0]+=0.07*np.exp(-pt*3.5)*np.sin(2*np.pi*notes[q]*pt)
    mus*=np.minimum(1,tt_/0.5)*np.minimum(1,(total-tt_)/1.2)
    vo=np.zeros(n)
    for v,st in zip(vos,starts):
        m=int(len(v)*sr/sr0); s2=np.interp(np.arange(m)*sr0/sr,np.arange(len(v)),v); a=int(st*sr); vo[a:a+m]+=s2[:n-a]
    vo=vo/np.max(np.abs(vo))*0.9
    envv=np.convolve(np.abs(vo),np.ones(int(.25*sr))/int(.25*sr),mode="same"); mix=vo+mus*(1-0.55*np.minimum(1,envv/0.05))
    mix=mix/np.max(np.abs(mix))*0.93; sf.write("mix.wav",np.stack([mix,mix],1),sr)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i","list.txt","-i","mix.wav","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",sp["out"]],check=True)
    outro=f"{HERE}/outro.mp4"
    if sp.get("outro",sp.get("brand",True)) and os.path.exists(outro):
        os.replace(sp["out"],"body.mp4")
        subprocess.run(["ffmpeg","-y","-loglevel","error","-i","body.mp4","-i",outro,"-filter_complex","[0:v]setsar=1[v0];[1:v]setsar=1,fade=t=in:st=0:d=0.25:color=0x0E3B3A[v1];[v0][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]","-map","[v]","-map","[a]","-c:v","libx264","-preset","medium","-crf","23","-maxrate","9M","-bufsize","18M","-r","30","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",sp["out"]],check=True)
    print(sp["out"],"total",round(total,2))
if __name__=="__main__": main(sys.argv[1])
