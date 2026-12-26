"""Look for Japanese speech in movie sound with Whisper, offline. Run it with the Python in tools/whisper/venv.

    tools/whisper/venv/Scripts/python -X utf8 tools/movie_speech.py OUT.json FILE.wav ...

Whisper invents text over music, so each line comes with the numbers needed to doubt it:
nospeech (high = probably no voice), logprob (below about -1 = a guess), vad = seconds a separate voice detector heard."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel
from faster_whisper.vad import VadOptions, get_speech_timestamps

TOOLS = Path(__file__).resolve().parent
MODEL = TOOLS / "whisper" / "large-v3-turbo"
FFMPEG = next((TOOLS / "ffmpeg").rglob("ffmpeg.exe"))


def decode_audio(path):  # faster-whisper's own version breaks with current PyAV
    raw = subprocess.run([str(FFMPEG), "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         check=True, stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw, np.float32).copy()


def main():
    model = WhisperModel(str(MODEL), device="cpu", compute_type="int8", cpu_threads=3, local_files_only=True)
    res = {}
    for f in sys.argv[2:]:
        audio = decode_audio(f)
        voiced = get_speech_timestamps(audio, VadOptions(threshold=0.5))
        segs, _ = model.transcribe(audio, language="ja", beam_size=5, vad_filter=False, condition_on_previous_text=False)
        rows = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
                 "nospeech": round(s.no_speech_prob, 2), "logprob": round(s.avg_logprob, 2)} for s in segs]
        name = Path(f).stem
        res[name] = {"seconds": round(len(audio) / 16000, 1),
                     "vad": [[round(v["start"] / 16000, 1), round(v["end"] / 16000, 1)] for v in voiced], "lines": rows}
        Path(sys.argv[1]).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(name, res[name]["seconds"], "s, voice detector", round(sum(b - a for a, b in res[name]["vad"]), 1), "s", flush=True)
        for r in rows:
            print("  ", r["start"], r["end"], r["nospeech"], r["logprob"], r["text"], flush=True)


if __name__ == "__main__":
    main()
