"""Burn Bookfilm single-line captions onto a timed 1080p30 master. Local, no network."""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import re
import subprocess as sp
import tempfile
import os

FF = ['ffmpeg', '-v', 'error', '-nostdin', '-n', '-threads', '4']
FPS = 30

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def load_style(path, n):
    obj = json.loads(path.read_text(encoding='utf-8-sig')) if path else {}
    allowed = {'notice','windows','darken','fade','short_shade'}
    require(isinstance(obj,dict) and not set(obj)-allowed, '样式含未知字段')
    note = obj.get('notice','')
    require(isinstance(note,str) and (not note or len(note.splitlines()) == 1), '声明须为单行')
    windows = obj.get('windows',[])
    require(bool(note.strip()) == bool(windows), 'notice 和 windows 需同时提供')
    dark = obj.get('darken',[])
    fade = obj.get('fade')
    short = obj.get('short_shade',False)
    require(type(short) is bool, 'short_shade 须为布尔值')
    for seq,count in [(windows,4),(dark,2),([] if fade is None else [fade],2)]:
        prev = 0
        for row in seq:
            require(len(row)==count and all(type(x) in (int,float) for x in row)
                    and prev <= row[0] < row[-1] <= n/FPS+.00051 and row==sorted(row),
                    f'时间范围须升序且不能重复、重叠或越界 {row}')
            prev = row[-1]
    return note, windows, dark, fade, short

def frame(t):
    m = re.fullmatch(r'(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})',t)
    require(m, '无效 SRT 时间 '+t)
    h,mi,s,ms = map(int,m.groups())
    return round((((h*60+mi)*60+s)*1000+ms)*FPS/1000)

def cues(path,n):
    texts = ['']*n
    end = 0
    for i,block in enumerate(re.split(r'\n[ \t]*\n+',path.read_text(encoding='utf-8-sig').strip()),1):
        rows = block.splitlines()
        require(len(rows)==3 and rows[0].strip()==str(i), f'第 {i} 条需连续编号、时间和单行字幕')
        a,b = map(frame,re.split(r'\s*-->\s*',rows[1].strip()))
        txt = rows[2].strip()
        require(end<=a<b<=n, f'第 {i} 条重叠、越界或太短')
        require(txt and not any(x in txt for x in ('|','<#','<i>','<b>','<font','{\\')),f'第 {i} 条请清除语音或排版标记')
        texts[a:b] = [txt]*(b-a)
        end = b
    return texts,end,i

def ease(a,b,t):
    if a == b:
        return int(t>=b)
    u = max(0,min(1,(t-a)/(b-a)))
    return u*u*(3-2*u)

def controls(texts,style):
    note,windows,dark,fade,short = style
    for i,txt in enumerate(texts):
        t = i/FPS
        a = max((ease(s,p,t)-ease(q,e,t) for s,p,q,e in windows),default=0)
        f = 1-ease(*fade,t) if fade else 1
        boost = 1 if any(s<=t<e for s,e in dark) else (.32 if short else 0)
        yield txt,note,round(a,6),round(f,6),boost

def font_at(folder,weight):
    from fontTools.ttLib import TTFont
    path=folder/f'GlowSansSC-Normal-{weight}.otf'
    require(path.is_file(),f'缺少字库 {path}，请用 --fonts 指向字体目录')
    tt=TTFont(path)
    require(tt['OS/2'].usWeightClass=={'Bold':700,'Medium':600}[weight],f'字重不符 {weight}')
    return tt,tt.getBestCmap(),tt.getGlyphSet(),tt['head'].unitsPerEm

def renderer(folder):
    import sys
    if sys.platform == 'darwin':
        import ctypes
        from ctypes.util import find_library
        if not find_library('cairo'):
            for loc in ['/opt/homebrew/lib/libcairo.2.dylib','/usr/local/lib/libcairo.2.dylib']:
                if Path(loc).is_file():
                    os.environ['DYLD_FALLBACK_LIBRARY_PATH']=str(Path(loc).parent)+os.pathsep+os.environ.get('DYLD_FALLBACK_LIBRARY_PATH','')
                    break
    import cairocffi as cr
    from fontTools.pens.cairoPen import CairoPen
    @lru_cache(None)
    def font(weight):
        return font_at(folder,weight)

    def ink(ctx,col,alpha=1):
        ctx.set_source_rgba(*[int(col[i:i+2],16)/255 for i in (0,2,4)],alpha)

    @lru_cache(64)
    def label(s,pt,weight,col,stroke,tracking):
        _,cm,g,n=font(weight)
        missing=''.join(sorted({ch for ch in s if ord(ch) not in cm}))
        require(not missing, f'字库缺少 {missing!r}，请检查字幕 {s!r}')
        scale=pt/n
        glyphs=[g[cm[ord(ch)]] for ch in s]
        advance=sum(gl.width*scale for gl in glyphs)+tracking*(len(glyphs)-1)
        require(advance<1660, f'字幕宽 {advance:.0f} px，请按语义分句 {s}')
        w,h=int(advance+52),int(pt*1.67+34)
        im=cr.ImageSurface(cr.FORMAT_ARGB32,w,h)
        c=cr.Context(im)
        c.set_line_join(cr.LINE_JOIN_ROUND)
        asc=int(pt*1.13)+13
        x=25
        for gl in glyphs:
            c.save()
            c.translate(x,asc)
            c.scale(scale,-scale)
            gl.draw(CairoPen(g,c))
            c.restore()
            x+=gl.width*scale+tracking
        for size,fade in [(stroke+7,.10),(stroke+3,.18),(stroke,.46)]:
            ink(c,'150e0b',fade)
            c.set_line_width(size)
            c.stroke_preserve()
        ink(c,col)
        c.fill()
        return im,advance,asc

    def layer(state,path):
        txt,note,a,f,boost=state
        im=cr.ImageSurface(cr.FORMAT_ARGB32,1920,288)
        c=cr.Context(im)
        c.translate(0,-792)
        g=cr.LinearGradient(0,795,0,1080)
        if boost:
            for x,v in [(0,0),(.30,.088+.064*boost),(.61,.44+.30*boost),(1,.71+.1*boost)]:
                g.add_color_stop_rgba(x,.052,.036,.028,v*f)
        else:
            for x,v in [(0,0),(.26,.101),(.62,.623),(1,.723)]:
                g.add_color_stop_rgba(x,.023,.043,.066,v*f)
        c.set_source(g)
        c.rectangle(0,795,1920,285)
        c.fill()
        def put(y,alpha,*args):
            img,advance,asc=label(*args)
            c.set_source_surface(img,round(960-.5*advance-25),round(y-asc))
            c.paint_with_alpha(alpha)
        if txt:
            put(988,1,txt,50,'Bold','fffefb',3.42,1.28)
        if a>=.002:
            put(1041,a,note,25,'Medium','f7f7ef',1.85,.78)
        im.write_to_png(str(path))
    return layer

def probe(p):
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',p]))
    def track(t):
        streams=[s for s in meta['streams'] if s['codec_type']==t]
        require(len(streams)==1,f'需要且仅支持一条 {t} 轨')
        return streams[0]
    v,a=track('video'),track('audio')
    require((v['width'],v['height'],v['avg_frame_rate'],v['r_frame_rate'])==(1920,1080,'30/1','30/1'),'需要 1080p 30 fps 母版')
    n=int(v['nb_frames'])
    require(n>0 and all(abs(float(s['start_time'])) < 1e-5 and abs(float(s['duration'])-n/30)<.001 for s in [v,a]),'请先将音画对齐同一起点与片长')
    require((a['codec_name'],a['sample_rate'],a['channels'])==('aac','48000',2),'需要 48 kHz 双声道 AAC')
    chapters=[(c.get('tags',{}).get('title'),round(float(c['start_time'])*30),round(float(c['end_time'])*30)) for c in meta['chapters']]
    return n,chapters

def ah(p):
    return sp.check_output(FF+['-i',p,'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-'])

def make(args):
    src,dest=args.master,args.output
    require(dest.suffix.lower()=='.mp4' and dest.parent.is_dir() and not os.path.lexists(dest),'输出须为新 MP4，父目录须已存在')
    n,chapters=probe(src)
    words,end,num=cues(args.srt,n)
    style=load_style(args.style,n)
    if style[3]:
        require(style[3][1]*FPS+.02>=end,'底色不应在口播结束前消失')
    draw=renderer(args.fonts)
    with tempfile.TemporaryDirectory(prefix='.type-',dir=dest.parent.resolve()) as d:
        folder=Path(d)
        parts=[]
        last=None
        for i,st in enumerate(controls(words,style)):
            if st==last:
                parts[-1][1]+=1
                continue
            png=folder/f's{i:05d}.png'
            draw(st,png)
            parts.append([png.name,1])
            last=st
        lst=folder/'index.txt'
        lst.write_text("ffconcat version 1.0\n"+''.join(f"file '{p}'\noption framerate 30\nduration {v/30:.9f}\n" for p,v in parts+[[parts[-1][0],1]]))
        tmp=folder/'picture.mp4'
        dst=folder/'movie.mp4'
        # Separate passes avoid truncating AAC with a video-frame output limit.
        sp.run(FF+['-i',src,'-f','concat','-safe','0','-i',lst,'-filter_complex_threads','3',
          '-filter_complex','[1:v]fps=30,format=yuva420p[bar];[0:v][bar]overlay=x=0:y=792:eof_action=repeat,format=yuv420p[v]',
          '-map','[v]','-frames:v',str(n),'-an','-map_chapters','-1','-c:v','libx264','-g','60','-preset','veryfast',
          '-threads','9','-crf','15','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
          '-video_track_timescale','60000','-movie_timescale','240000',tmp],check=True)
        sp.run(FF+['-i',tmp,'-i',src,'-map','0:v:0','-map','1:a:0','-map_chapters','1','-map_metadata','1',
          '-metadata','title='+dest.stem,'-c','copy','-movflags','+faststart','-video_track_timescale','60000',
          '-movie_timescale','240000',dst],check=True)
        require(probe(dst)==(n,chapters) and ah(src)==ah(dst),'音轨、帧数或章节不一致')
        os.link(dst,dest)
    print(f'{dest}  {num} 条字幕 / {n} 帧 / {len(chapters)} 章，音轨一致')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('master','srt','output'):
        parser.add_argument(name,type=Path)
    parser.add_argument('--style',type=Path)
    parser.add_argument('--fonts',type=Path,default=Path(__file__).resolve().parent.parent/'assets/fonts')
    try:
        make(parser.parse_args())
    except (ValueError,KeyError,TypeError,OSError,sp.CalledProcessError) as err:
        parser.exit(1,str(err)+'\n')
