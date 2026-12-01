#!/usr/bin/env python3
"""Tách người nói bằng sherpa-onnx (pyannote-segmentation-3.0 ONNX + embedding), CPU.
python diarize_sherpa.py IN_WAV OUT_JSON --emb emb.onnx [--threshold 0.5 | --speakers N] [--threads 4]
OUT_JSON: {"duration": s, "elapsed": s, "turns": [{"start","end","speaker"}]}"""
import argparse, json, time
import numpy as np, soundfile as sf, sherpa_onnx

ap = argparse.ArgumentParser()
ap.add_argument("wav"); ap.add_argument("out")
ap.add_argument("--emb", required=True)
ap.add_argument("--seg", default="sherpa-onnx-pyannote-segmentation-3-0/model.onnx")
ap.add_argument("--threshold", type=float, default=0.5)
ap.add_argument("--speakers", type=int, default=-1)
ap.add_argument("--threads", type=int, default=4)
a = ap.parse_args()

cfg = sherpa_onnx.OfflineSpeakerDiarizationConfig(
    segmentation=sherpa_onnx.OfflineSpeakerSegmentationModelConfig(
        pyannote=sherpa_onnx.OfflineSpeakerSegmentationPyannoteModelConfig(model=a.seg), num_threads=a.threads),
    embedding=sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=a.emb, num_threads=a.threads),
    clustering=sherpa_onnx.FastClusteringConfig(num_clusters=a.speakers, threshold=a.threshold),
    min_duration_on=0.3, min_duration_off=0.5,
)
assert cfg.validate(), "config sai"
sd = sherpa_onnx.OfflineSpeakerDiarization(cfg)
audio, sr = sf.read(a.wav, dtype="float32", always_2d=True)
audio = audio[:, 0]
assert sr == sd.sample_rate, f"cần {sd.sample_rate} Hz"
t0 = time.time()
res = sd.process(audio).sort_by_start_time()
turns = [{"start": round(r.start, 2), "end": round(r.end, 2), "speaker": int(r.speaker)} for r in res]
json.dump({"duration": len(audio) / sr, "elapsed": round(time.time() - t0, 1), "turns": turns}, open(a.out, "w"))
spk = {}
for t in turns:
    spk[t["speaker"]] = spk.get(t["speaker"], 0) + t["end"] - t["start"]
print(f"{a.emb} thr={a.threshold}: {len(spk)} người, {len(turns)} lượt, {time.time()-t0:.0f}s; giây nói/người:",
      {k: round(v) for k, v in sorted(spk.items(), key=lambda x: -x[1])})
