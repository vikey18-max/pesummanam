import sys, os, subprocess
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__))
def run(mode,w,h,dur,out=None,stills=None):
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        pg=b.new_page(viewport={"width":w,"height":h}); pg.goto(f"file://{H}/anim.html?mode={mode}")
        pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500); pg.evaluate("fit()")
        if stills:
            for t in stills:
                pg.evaluate(f"render({t})"); pg.screenshot(path=f"still-{mode}-{w}-{t}.jpg",type="jpeg",quality=80)
        else:
            tmp=out+".part.mp4"
            ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-framerate","30","-c:v","mjpeg","-i","-","-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
            for i in range(int(dur*30)):
                pg.evaluate(f"render({i/30})"); ff.stdin.write(pg.screenshot(type="jpeg",quality=92))
            ff.stdin.close()
            if ff.wait()==0: os.replace(tmp,out)
        b.close()
if __name__=="__main__":
    if sys.argv[1]=="stills":
        run("intro",1080,1920,4,stills=[0.5,1.3,3.0]); run("outro",1080,1920,5,stills=[1.2,3.5])
    else:
        run("intro",1080,1920,4,"intro-v.mp4"); run("outro",1080,1920,5,"outro-v.mp4"); run("intro",1920,1080,4,"intro-h.mp4"); run("outro",1920,1080,5,"outro-h.mp4")
