"""Ghép video HDSD hợp đồng: mỗi phần (timeline-pN.json) cắt đoạn chuẩn bị + trộn lời → part mp4, rồi nối các phần.
Chạy: python3 build.py  (mặc định p1..p6) — xuất huong-dan-xuat-hang-hop-dong.mp4 + bản nhẹ."""
import json, subprocess, sys, os

PARTS = sys.argv[1:] or ['p1', 'p2', 'p3', 'p4a', 'p4b', 'p4c', 'p5a', 'p5b', 'p6', 'p7a', 'p7b', 'p8']
OUT = 'huong-dan-xuat-hang-hop-dong.mp4'
os.makedirs('build', exist_ok=True)


def build_part(part):
    t = json.load(open(f'timeline-{part}.json'))
    cuts = sorted(c for c in t['cuts'] if c[1] > c[0])
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', t['webm']],
                               capture_output=True, text=True).stdout.strip())
    keep, pos = [], 0.0
    for a, b in cuts:
        if a > pos:
            keep.append((pos, a))
        pos = max(pos, b)
    if pos < dur:
        keep.append((pos, dur))

    def shift(x):
        return x - sum(min(b, x) - a for a, b in cuts if a < x)

    args = ['ffmpeg', '-y', '-loglevel', 'error', '-i', t['webm']]
    for s in t['timeline']:
        args += ['-i', s['file']]
    # boxes (tuỳ chọn): khung tô sáng vẽ thêm [bắt đầu, kết thúc, x, y, w, h] theo giờ webm gốc
    fc, box = [], ''.join(f"drawbox=x={x}:y={y}:w={w}:h={h}:color=0xf59e0b:t=3:enable='between(t,{a:.2f},{b:.2f})'," for a, b, x, y, w, h in t.get('boxes', []))
    for k, (a, b) in enumerate(keep):
        fc.append(f"[0:v]{box}trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS[v{k}]")
    fc.append(''.join(f'[v{k}]' for k in range(len(keep))) + f"concat=n={len(keep)}:v=1:a=0,fps=25[vout]")
    labels = []
    for k, s in enumerate(t['timeline'], start=1):
        ms = int(round((shift(s['start']) + 0.4) * 1000))
        fc.append(f"[{k}:a]aresample=48000,adelay={ms}|{ms}[a{k}]")
        labels.append(f'[a{k}]')
    total = sum(b - a for a, b in keep)
    fc.append(''.join(labels) + f"amix=inputs={len(labels)}:normalize=0,volume=1.15,alimiter=limit=0.89:level=false,apad,atrim=0:{total:.3f}[aout]")
    out = f'build/{part}.mp4'
    args += ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]', '-c:v', 'libx264', '-preset', 'medium',
             '-crf', '22', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-b:a', '192k', out]
    subprocess.run(args, check=True)
    print(part, 'cuts', [(round(a, 1), round(b, 1)) for a, b in cuts], f'{total:.1f}s')
    return out


files = [build_part(p) for p in PARTS]
with open('build/list.txt', 'w') as f:
    f.write(''.join(f"file '{os.path.abspath(x)}'\n" for x in files))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'build/list.txt', '-c', 'copy',
                '-movflags', '+faststart', OUT], check=True)
light = OUT.replace('.mp4', '-ban-nhe.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', OUT, '-c:v', 'libx264', '-preset', 'slow', '-crf', '27',
                '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-b:a', '128k', '-movflags', '+faststart', light], check=True)
for f in (OUT, light):
    print(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration,size', '-of', 'default=nw=1', f],
                         capture_output=True, text=True).stdout.replace('\n', ' '), f)
