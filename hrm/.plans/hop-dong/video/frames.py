import json, subprocess, sys, os
part = sys.argv[1]; off = float(sys.argv[2]) if len(sys.argv) > 2 else 1.8
t = json.load(open(f'timeline-{part}.json'))
out = f'/private/tmp/claude-501/-Users-dnsnamdang-Documents-DNSMEDIA-websites-ERP-HRM/15c004ef-ebba-4adf-9901-8f6c0704cff7/scratchpad/fr-{part}'
os.makedirs(out, exist_ok=True)
files = []
for s in t['timeline']:
    ts = s['start'] + min(off, s['dur'])
    f = f"{out}/s{s['i']:02d}.png"
    subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',f'{ts:.2f}','-i',t['webm'],'-frames:v','1','-vf','scale=800:-1',f], check=True)
    files.append(f)
# lưới 3 cột
for k in range(0, len(files), 9):
    grp = files[k:k+9]
    args = ['ffmpeg','-y','-loglevel','error']
    for f in grp: args += ['-i', f]
    n = len(grp); cols = 3
    layout = '|'.join(f'{(j%cols)*800}_{(j//cols)*450}' for j in range(n))
    args += ['-filter_complex', ''.join(f'[{j}:v]' for j in range(n)) + f'xstack=inputs={n}:layout={layout}:fill=black' if n > 1 else 'null', f'{out}/grid{k//9}.png']
    subprocess.run(args, check=True)
print(out, len(files))
