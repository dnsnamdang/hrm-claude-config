# python3 kiem.py p1 [p2 ...]: ghép khung cuối mỗi bước thành lưới raw/<p>/luoi-N.png (16 khung/ảnh)
import json,subprocess,sys
for part in sys.argv[1:]:
    t=json.load(open(f'timeline-{part}.json')); fs=[]
    for s in t['timeline']:
        f=f"raw/{part}/f{s['i']:02d}.png"
        nxt=t['timeline'][s['i']+1]['start'] if s['i']+1<len(t['timeline']) else s['start']+s['dur']+.6
        subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(nxt-.3),'-i',t['webm'],'-frames:v','1','-vf','scale=800:450',f],check=True); fs.append(f)
    for k in range(0,len(fs),12):
        g=fs[k:k+12]; a=[]
        for f in g: a+=['-i',f]
        lay='|'.join(f'{(i%3)*800}_{(i//3)*450}' for i in range(len(g)))
        fc=f"xstack=inputs={len(g)}:layout={lay}:fill=black" if len(g)>1 else 'null'
        subprocess.run(['ffmpeg','-y','-loglevel','error']+a+['-filter_complex',fc,f'raw/{part}/luoi-{k//12}.png'],check=True)
        print(f'raw/{part}/luoi-{k//12}.png')
