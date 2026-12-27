from PIL import Image,ImageFont,ImageDraw
from subprocess import Popen,PIPE
from functools import lru_cache
import wave,random,math,struct
@lru_cache(None)
def font(n,title=False):
    return ImageFont.truetype('Montserrat_700Bold.ttf' if title else 'ChmodMono.ttf',n)
ink='#1b2223'
def frame(i):
    end=i>=243
    im=Image.new('RGB',(1080,1080),'#306f5b' if end else '#f4f5f2')
    d=ImageDraw.Draw(im)
    def write(x,y,s,n,title=False,c=ink,anchor='ls'):
        d.text((x,y),s,font=font(n,title),anchor=anchor,fill=c,embedded_color=True,features=['ss01'] if s.isdigit() else [],stroke_width=1 if title else 0)
    if end:
        for j,y in enumerate([77,190,303,808,921,1034]):
            for k in range(7):
                write(77+154*k,y,['rwx','r-x','rw-','r--','--x','---'][(j+k+i//14)%6],60,False,['#f2cd69','#f2f3dd','#9fdfc5'][(j+k)%3],'ms')
        write(540,554,'Chmod Mono',139,True,'white','ms')
        write(540,635,'One font. 512 modes.',42,True,'white','ms')
    elif i<152:
        title=['This is a font.'] if i<61 else ['It reads Linux','permissions.']
        for j,s in enumerate(title):write(62,133+90*j,s,83,True)
        s=next(s for t,s in [(140,'644'),(134,'64'),(128,'6'),(122,''),(116,'75'),(28,'754'),(19,'75'),(10,'7'),(0,'')] if i>=t)
        n=475
        write(540,745,s,n,anchor='ms')
        if i<50 or 76<=i<102 or i>=116:
            x=540+len(s)*n*.3+8
            d.rectangle((x,389,x+9,765),fill=ink)
    else:
        write(62,130,'And it’s still just text.',76,True)
        for j,s in enumerate(['chmod 754 run.sh','chmod 644 notes','chmod 600 key','chmod 700 bin/','chmod 755 build']):
            if i>=152+j*7:
                y=341+j*157
                if i>=209:d.rectangle((59,y-94,64+57*len(s),y+35),fill='#c7dffb')
                write(64,y,s,95)
    return im
random.seed(5)
samples=[0.]*240000
for idx in (10,19,28,116,122,128,134,140,152,159,166,173,180,209,243):
    freq=random.uniform(750,1400)
    for k in range(3300):
        t=k/48000
        samples[idx*800+k]=.24*math.exp(-t*106)*(random.uniform(-1,1)+math.sin(t*freq*6.28)+.8*math.sin(t*1420))
with wave.open('keys.wav','wb') as w:
    w.setparams((1,2,48000,0,'NONE',''))
    w.writeframes(struct.pack('<240000h',*(int(x*32767) for x in samples)))
p=Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1080x1080 -r 60 -i - -i keys.wav -c:v libx264 -threads 4 -crf 15 -pix_fmt yuv420p -c:a aac -movflags +faststart ChmodMono.mp4'.split(),stdin=PIPE)
for i in range(300):
    im=frame(i)
    if i in (80,220,260): im.resize((360,360)).save(f'preview{i}.png')
    p.stdin.write(im.tobytes())
p.stdin.close()
assert p.wait()==0
