#!/usr/bin/env python3
"""Meeting — AI tạo biên bản: chuyển file ghi âm cuộc họp thành chữ (tiếng Việt) bằng faster-whisper chạy CPU.

Gọi từ Laravel (Modules/Assign/Services/MeetingAi/WhisperRunner.php):
    python transcribe.py IN_AUDIO OUT_JSON --model DIR [--prompt "..."] [--hotwords "..."] [--threads 4] [--beam 5]

Kết quả OUT_JSON: {"duration": float, "segments": [{"start": float, "end": float, "text": str}]}
Lỗi ⇒ in lý do ra stderr, exit code khác 0.

Thông số chốt từ đợt thử 20/11/2026 (.plans/meeting-bien-ban-tu-dong/design.md):
- ffmpeg lọc nhiễu + chuẩn hoá âm lượng, mono 16 kHz (tăng chất lượng rõ rệt)
- large-v3 int8, beam 5, VAD, condition_on_previous_text=False, hallucination_silence_threshold=2
- bỏ câu Whisper hay bịa ở cuối file ("Hãy subscribe cho kênh…")
- 30/11: --hotwords = thuật ngữ + tên người dự (config/meeting_ai_glossary.php) — design-toi-uu-chat-luong.md
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

FFMPEG_FILTER = (
    "highpass=f=100,lowpass=f=7500,afftdn=nf=-25,dynaudnorm=f=150:g=15,"
    "loudnorm=I=-16:TP=-1.5:LRA=11"
)

# Câu Whisper hay bịa (học từ video YouTube), thường rơi vào đoạn im lặng cuối file
HALLUCINATION_RE = re.compile(
    r"(subscribe|đăng ký kênh|đăng kí kênh|like và share|cảm ơn các bạn đã (theo dõi|xem|lắng nghe)"
    r"|hẹn gặp lại các bạn|ghiền mì gõ|la la school)",
    re.IGNORECASE,
)
TAIL_SECONDS = 30.0


def clean_audio(src: str, dst: str) -> None:
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", src,
           "-af", FFMPEG_FILTER, "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", dst]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode != 0:
        raise RuntimeError("ffmpeg lỗi: " + proc.stderr.decode("utf-8", "replace")[-500:])


def read_wav(path: str):
    """Đọc WAV mono 16 kHz s16le thành mảng float32 — tự đọc để không phụ thuộc PyAV (bản PyAV mới lỗi với
    faster-whisper 1.2.1 trên Python 3.14: "open() got an unexpected keyword argument 'metadata_errors'")."""
    import wave
    import numpy as np

    with wave.open(path, "rb") as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2 or w.getframerate() != 16000:
            raise RuntimeError("WAV sau ffmpeg không đúng mono/16 kHz/16 bit")
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


# Câu kiểu kênh YouTube không bao giờ là lời trong cuộc họp ⇒ bỏ ở MỌI vị trí (đo 30/11: bật hotwords làm Whisper
# chèn "Hãy đăng ký kênh để ủng hộ kênh…" giữa file, không chỉ ở cuối)
ANYWHERE_RE = re.compile(r"(subscribe|đăng k[ýí] kênh|ủng hộ kênh|like và share|ghiền mì gõ|la la school)", re.IGNORECASE)


def drop_hallucinations(segments, duration):
    out = []
    for s in segments:
        if ANYWHERE_RE.search(s["text"]):
            continue
        in_tail = duration and s["start"] >= duration - TAIL_SECONDS
        if in_tail and HALLUCINATION_RE.search(s["text"]):
            continue
        out.append(s)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--model", required=True, help="thư mục model faster-whisper large-v3")
    ap.add_argument("--prompt", default="")
    ap.add_argument("--hotwords", default="", help="từ hay gặp (thuật ngữ, tên người) — faster-whisper >= 1.0")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--beam", type=int, default=5)
    a = ap.parse_args()

    from faster_whisper import WhisperModel  # import muộn để --help chạy được khi chưa cài

    with tempfile.TemporaryDirectory(prefix="meeting-ai-") as tmp:
        wav = os.path.join(tmp, "clean.wav")
        clean_audio(a.input, wav)

        model = WhisperModel(a.model, device="cpu", compute_type="int8", cpu_threads=a.threads)
        segs, info = model.transcribe(
            read_wav(wav),
            language="vi",
            beam_size=a.beam,
            temperature=[0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
            condition_on_previous_text=False,
            compression_ratio_threshold=2.4,
            log_prob_threshold=-1.0,
            no_speech_threshold=0.6,
            word_timestamps=True,
            hallucination_silence_threshold=2.0,
            vad_filter=True,
            initial_prompt=a.prompt or None,
            hotwords=a.hotwords or None,
        )
        segments = []
        for s in segs:
            text = s.text.strip()
            if text:
                segments.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": text})

    duration = float(getattr(info, "duration", 0.0) or 0.0)
    segments = drop_hallucinations(segments, duration)

    tmp_out = a.output + ".tmp"
    with open(tmp_out, "w", encoding="utf-8") as f:
        json.dump({"duration": duration, "segments": segments}, f, ensure_ascii=False)
    os.replace(tmp_out, a.output)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 — Laravel đọc stderr để ghi lỗi
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(1)
