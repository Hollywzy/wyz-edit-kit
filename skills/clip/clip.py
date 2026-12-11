#!/usr/bin/env python3
"""clip.py: the machine steps of the Clip skill (wyz-edit-kit; based on the Signal Service clip script, free to use and change).

  python3 clip.py listen <video file or link> [--model small]
      Finished video (local file, VOD, YouTube...). Writes clip_work/<name>/transcript.txt
      (every line with its start and end second) and words.json.

  python3 clip.py live <stream link> [--segment 300] [--max-hours 8]
      Records a stream WHILE it is live, in chunks of --segment seconds, until the stream ends,
      --max-hours passes, or a file called STOP appears in the folder. Prints the folder first.
  python3 clip.py catchup <live folder> [--model small]
      Transcribes every finished chunk not done yet and appends it to transcript.txt / words.json,
      with times counted from the start of the recording. Run it again whenever you want new moments.

  python3 clip.py cut <video file or live folder> <picks.json> [--layout blur|crop]
      Writes <folder>/shorts/NN-<title>.mp4 (1080x1920, captions burned in) and appends to posts.txt.
      Numbering continues after clips already in the folder, so nothing is overwritten.

Needs: Python 3.9+, ffmpeg with libass (captions), `pip install faster-whisper`, and `pip install yt-dlp` for links.
Everything runs on your own computer. Only clip videos you own or have permission to clip.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

SECONDS_PER_MINUTE = 60
SEGMENT_DEFAULT = 300
MAX_HOURS_DEFAULT = 8.0
POLL_SECONDS = 5
FFMPEG_CANDIDATES = [
    os.environ.get("FFMPEG", ""),
    "ffmpeg",
    "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg",
    "/usr/local/opt/ffmpeg-full/bin/ffmpeg",
]
YTDLP_FORMAT = "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b"
LIVE_FORMAT = "bv*[height<=1080]+ba/b[height<=1080]/best"


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, **kw)


def ytdlp_cmd() -> list[str]:
    """The yt-dlp program if installed (usually newest), else the Python module."""
    exe = shutil.which("yt-dlp")
    return [exe] if exe else [sys.executable, "-m", "yt_dlp"]


def fail(msg: str) -> None:
    sys.exit(f"clip.py: {msg}")


def has_ass(ff: str) -> bool:
    try:
        out = subprocess.run([ff, "-hide_banner", "-filters"], capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.TimeoutExpired):
        return False
    return re.search(r"^\s*\S*\s+ass\s", out, re.M) is not None


def find_ffmpeg(need_captions: bool) -> str:
    """First ffmpeg that works; when burning captions it must have the ass filter (libass)."""
    found = [c for c in FFMPEG_CANDIDATES if c and shutil.which(c)]
    if not found:
        fail("ffmpeg not found. Install it: brew install ffmpeg (Mac), winget install ffmpeg (Windows).")
    if not need_captions:
        return found[0]
    for c in found:
        if has_ass(c):
            return c
    fail("your ffmpeg cannot burn captions (no libass). Mac: brew install ffmpeg-full, "
         "then set FFMPEG=/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg")
    return ""


def slug(text: str, limit: int = 60) -> str:
    """Filename-safe name; text with no Latin letters gets a short hash so different names never collide."""
    s = re.sub(r"[^A-Za-z0-9_-]+", "-", text).strip("-")[:limit]
    return s or "video-" + hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]


def require_url(src: str) -> str:
    """Links only: anything else could be read by yt-dlp as an option."""
    if not re.match(r"^https?://", src):
        fail(f"not a link: {src!r} (it must start with http:// or https://)")
    return src


def workdir(video: str) -> str:
    d = os.path.join("clip_work", slug(os.path.splitext(os.path.basename(video))[0]))
    os.makedirs(d, exist_ok=True)
    return d


def download(src: str) -> str:
    """Downloads a link; the file is named after the site and video id, so two links never share a file."""
    os.makedirs("clip_work", exist_ok=True)
    out = run([*ytdlp_cmd(), "-q", "-f", YTDLP_FORMAT, "--merge-output-format", "mp4", "--no-simulate",
               "--print", "after_move:filepath", "-o", os.path.join("clip_work", "%(extractor_key)s-%(id)s.%(ext)s"),
               "--", require_url(src)], capture_output=True, text=True).stdout.strip().splitlines()
    if not out or not os.path.exists(out[-1]):
        fail("download finished but the file was not found")
    return out[-1]


def write_json(path: str, data) -> None:
    """Write to a temp file first, so a reader never sees half a file."""
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
    os.replace(tmp, path)


def read_json(path: str, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def transcribe(media: str, model: str, offset: float = 0.0) -> tuple[list, list, float]:
    """Returns (transcript lines, words, duration). Times are shifted by offset seconds."""
    ff = find_ffmpeg(need_captions=False)
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "audio.wav")
        run([ff, "-nostdin", "-loglevel", "error", "-y", "-i", media, "-vn", "-ac", "1", "-ar", "16000", wav])
        from faster_whisper import WhisperModel
        segs, info = WhisperModel(model, compute_type="int8").transcribe(wav, word_timestamps=True, vad_filter=True)
        lines, words = [], []
        for s in segs:
            lines.append(f"[{s.start + offset:.1f}-{s.end + offset:.1f}] {s.text.strip()}")
            for w in s.words or []:
                words.append([w.word.strip(), round(w.start + offset, 2), round(w.end + offset, 2)])
    return lines, words, info.duration


def listen(src: str, model: str = "small") -> None:
    t0 = time.time()
    if src.startswith("http"):
        src = download(src)
    d = workdir(src)
    lines, words, dur = transcribe(src, model)
    write_json(os.path.join(d, "words.json"), words)
    with open(os.path.join(d, "transcript.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print(json.dumps({"video": src, "folder": d, "minutes": round(dur / SECONDS_PER_MINUTE, 1), "lines": len(lines),
                      "words": len(words), "seconds_taken": round(time.time() - t0)}))


# ---------------------------------------------------------------- live recording

def live_folder(url: str) -> str:
    parts = [p for p in url.split("?")[0].rstrip("/").split("/") if p and p.lower() not in ("live", "watch")]
    name = slug(parts[-1].lstrip("@") if parts else "stream", 40)
    d = os.path.join("clip_work", f"live-{name}-{time.strftime('%Y%m%d-%H%M')}")
    os.makedirs(os.path.join(d, "segments"), exist_ok=True)
    return d


def write_status(d: str, **fields) -> None:
    path = os.path.join(d, "recording.json")
    write_json(path, {**read_json(path, {}), **fields})


def stream_urls(url: str) -> list[str]:
    """Direct stream addresses from yt-dlp: one (Twitch, Kick) or video + audio (YouTube)."""
    out = subprocess.run([*ytdlp_cmd(), "--no-warnings", "-g", "-f", LIVE_FORMAT, "--", require_url(url)],
                         capture_output=True, text=True)
    urls = [u for u in out.stdout.split("\n") if u.startswith("http")]
    if not urls:
        fail("could not open the stream: " + (out.stderr.strip().split("\n") or ["unknown error"])[-1][:300]
             + "\nIs it live right now? If yes, update yt-dlp (brew upgrade yt-dlp / pip install -U yt-dlp).")
    return urls


def start_recorder(url: str, d: str, segment: int) -> subprocess.Popen:
    ff = find_ffmpeg(need_captions=False)
    urls = stream_urls(url)
    inputs = [x for u in urls for x in ("-i", u)]
    audio_input = len(urls) - 1
    pattern = os.path.join(d, "segments", "seg_%05d.ts")
    return subprocess.Popen([ff, "-loglevel", "error", *inputs, "-map", "0:v:0?", "-map", f"{audio_input}:a:0?",
                             "-c", "copy", "-f", "segment", "-segment_time", str(segment), "-reset_timestamps", "1",
                             "-segment_format", "mpegts", pattern], stdin=subprocess.PIPE)


def stop_recorder(ffmpeg: subprocess.Popen) -> None:
    """Ask ffmpeg to finish cleanly (q), so the last chunk is playable."""
    if ffmpeg.poll() is None:
        try:
            ffmpeg.stdin.write(b"q")
            ffmpeg.stdin.flush()
            ffmpeg.wait(timeout=30)
        except (BrokenPipeError, subprocess.TimeoutExpired):
            ffmpeg.terminate()
            ffmpeg.wait()


def live(url: str, segment: int = SEGMENT_DEFAULT, max_hours: float = MAX_HOURS_DEFAULT) -> None:
    d = live_folder(require_url(url))
    print(json.dumps({"folder": d, "stop_with": os.path.join(d, "STOP")}), flush=True)
    write_status(d, url=url, segment_seconds=segment, started=time.strftime("%Y-%m-%d %H:%M:%S"), status="recording")
    ffmpeg = start_recorder(url, d, segment)
    deadline, reason = time.time() + max_hours * 3600, "stream ended"
    while ffmpeg.poll() is None:
        if os.path.exists(os.path.join(d, "STOP")):
            reason = "STOP file"
            break
        if time.time() > deadline:
            reason = f"max {max_hours} hours"
            break
        time.sleep(POLL_SECONDS)
    stop_recorder(ffmpeg)
    chunks = len(os.listdir(os.path.join(d, "segments")))
    status = "ended" if chunks else "failed"
    if not chunks:
        reason = "nothing recorded: the stream may be offline, private, or need a newer yt-dlp (brew upgrade yt-dlp)"
    write_status(d, status=status, ended=time.strftime("%Y-%m-%d %H:%M:%S"), reason=reason)
    print(json.dumps({"folder": d, "status": status, "reason": reason, "chunks": chunks}))
    if not chunks:
        sys.exit(1)


def probe_duration(path: str) -> float:
    ffprobe = os.path.join(os.path.dirname(shutil.which(find_ffmpeg(False)) or ""), "ffprobe")
    ffprobe = ffprobe if os.path.exists(ffprobe) else "ffprobe"
    out = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out) if out and out != "N/A" else 0.0


def load_index(d: str) -> list[dict]:
    return read_json(os.path.join(d, "segments.json"), [])


def recording(d: str) -> dict:
    rec = read_json(os.path.join(d, "recording.json"))
    if rec is None:
        fail(f"{d} is not a live folder (no recording.json)")
    return rec


def finished_chunks(d: str) -> list[str]:
    files = sorted(f for f in os.listdir(os.path.join(d, "segments")) if f.endswith(".ts"))
    return files if recording(d).get("status") == "ended" else files[:-1]  # the newest is still being written


def transcribe_chunk(d: str, f: str, start: float, model: str, segment: int) -> tuple[dict, list, list]:
    """One chunk -> (index entry, lines, words). A broken chunk is marked, not fatal, so catchup never gets stuck."""
    path = os.path.join(d, "segments", f)
    dur = probe_duration(path)
    entry = {"file": f, "start": round(start, 2), "dur": round(dur or segment, 2)}
    if not dur:
        entry["note"] = "length unknown, assumed the chunk length"
    try:
        lines, words, _ = transcribe(path, model, offset=start)
    except (subprocess.CalledProcessError, RuntimeError) as e:
        entry["error"] = f"could not transcribe: {e}"[:300]
        print(f"clip.py: skipped {f} ({entry['error']})", file=sys.stderr)
        return entry, [], []
    return entry, lines, words


def catchup(d: str, model: str = "small") -> None:
    """Transcribes new finished chunks, saving after each one so progress is never lost."""
    t0 = time.time()
    rec = recording(d)
    segment = int(rec.get("segment_seconds", SEGMENT_DEFAULT))
    index = load_index(d)
    done = {s["file"] for s in index}
    words_path = os.path.join(d, "words.json")
    words = read_json(words_path, [])
    new_lines = 0
    for f in [f for f in finished_chunks(d) if f not in done]:
        start = index[-1]["start"] + index[-1]["dur"] if index else 0.0
        entry, lines, w = transcribe_chunk(d, f, start, model, segment)
        words += w
        with open(os.path.join(d, "transcript.txt"), "a", encoding="utf-8") as fh:
            fh.write("".join(line + "\n" for line in lines))
        write_json(words_path, words)
        index.append(entry)
        write_json(os.path.join(d, "segments.json"), index)
        new_lines += len(lines)
    status = recording(d).get("status")
    print(json.dumps({"folder": d, "status": status, "new_lines": new_lines,
                      "transcribed_minutes": round(sum(s["dur"] for s in index) / SECONDS_PER_MINUTE, 1),
                      "seconds_taken": round(time.time() - t0)}))


def live_source(d: str, a: float, b: float, tmp: str) -> tuple[str, float]:
    """Joins the chunks that cover a..b into one file; returns (file, offset of a inside it)."""
    parts = [s for s in load_index(d) if s["start"] < b and s["start"] + s["dur"] > a and "error" not in s]
    if not parts:
        fail(f"no transcribed chunk covers {a:.1f}-{b:.1f}s; run catchup first")
    lst = os.path.join(tmp, "parts.txt")
    def quoted(path: str) -> str:
        return "'" + path.replace("'", "'\\''") + "'"

    with open(lst, "w", encoding="utf-8") as fh:
        fh.write("".join(f"file {quoted(os.path.abspath(os.path.join(d, 'segments', s['file'])))}\n" for s in parts))
    out = os.path.join(tmp, "joined.ts")
    run([find_ffmpeg(False), "-nostdin", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
         "-c", "copy", "-avoid_negative_ts", "make_zero", out])
    return out, a - parts[0]["start"]


# ---------------------------------------------------------------- cutting

def ass_time(t: float) -> str:
    t = max(0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def wrap(text: str, width: int) -> list[str]:
    out, line = [], ""
    for w in text.split():
        if line and len(line) + 1 + len(w) > width:
            out.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    return out + [line] if line else out


ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,7,2,2,60,60,470,1
Style: Title,Arial,62,&H00000000,&H00000000,&H00FFFFFF,&H00FFFFFF,-1,0,0,0,100,100,0,0,3,18,0,8,70,70,230,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def caption_chunks(words: list, a: float, b: float) -> list[list]:
    """Groups words into chunks of up to three words (max 18 letters), split at pauses and punctuation."""
    chunks, chunk = [], []
    for w in [w for w in words if w[1] >= a - 0.05 and w[2] <= b + 0.3]:
        txt = " ".join(x[0] for x in chunk + [w])
        gap = chunk and w[1] - chunk[-1][2] > 0.6
        if chunk and (len(chunk) >= 3 or len(txt) > 18 or gap or re.search(r"[.!?,]$", chunk[-1][0])):
            chunks.append(chunk)
            chunk = []
        chunk.append(w)
    return chunks + [chunk] if chunk else chunks


def make_ass(words: list, a: float, b: float, title: str, path: str) -> None:
    ev = []
    if title:
        ev.append(f"Dialogue: 1,{ass_time(0)},{ass_time(b - a)},Title,,0,0,0,,{(chr(92) + 'N').join(wrap(title, 26))}")
    chunks = caption_chunks(words, a, b)
    for i, c in enumerate(chunks):
        st = c[0][1] - a
        en = (chunks[i + 1][0][1] - a) if i + 1 < len(chunks) else min(c[-1][2] - a + 0.4, b - a)
        en = min(en, c[-1][2] - a + 1.2)
        text = " ".join(x[0] for x in c).upper().replace("{", "(").replace("}", ")")
        ev.append(f"Dialogue: 0,{ass_time(st)},{ass_time(en)},Cap,,0,0,0,,{text}")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(ASS_HEAD + "\n".join(ev) + "\n")


def video_filter(layout: str, ass: str) -> list[str]:
    if layout == "crop":
        return ["-vf", f"scale=-2:1920,crop=1080:1920,ass={ass}"]
    return ["-filter_complex",
            "[0:v]split[x][y];[x]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:4,"
            f"eq=brightness=-0.08[bg];[y]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,ass={ass}[v]",
            "-map", "[v]", "-map", "0:a?"]


def render_short(ff: str, src: str, start: float, length: float, layout: str, ass: str, name: str, out_dir: str) -> None:
    run([ff, "-nostdin", "-loglevel", "error", "-y", "-ss", f"{start:.2f}", "-i", src,
         *video_filter(layout, ass), "-t", f"{length:.2f}", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", name], cwd=out_dir)


def cut_one(ff: str, src: str, d: str, words: list, p: dict, n: int, layout: str, out_dir: str) -> dict:
    a, b = float(p["start"]), float(p["end"])
    title = p.get("title", "")
    name = f"{n:02d}-{slug(title.lower(), 40) if title else 'clip'}.mp4"
    ass = f"caps_{n:02d}.ass"
    make_ass(words, a, b, title, os.path.join(out_dir, ass))
    with tempfile.TemporaryDirectory() as tmp:
        media, start = live_source(d, a, b, tmp) if os.path.isdir(src) else (os.path.abspath(src), a)
        render_short(ff, media, start, b - a, layout, ass, name, out_dir)
    os.remove(os.path.join(out_dir, ass))
    post = (f"{name}\nTitle: {title}\nCaption: {p.get('caption', '')}\n"
            f"From {int(a // 60)}:{int(a % 60):02d} to {int(b // 60)}:{int(b % 60):02d} of the original\n")
    return {"file": os.path.join(out_dir, name), "seconds": round(b - a, 1), "title": title, "post": post}


def cut(src: str, picks_path: str, layout: str = "blur") -> None:
    t0 = time.time()
    ff = find_ffmpeg(need_captions=True)
    d = src if os.path.isdir(src) else workdir(src)
    words = read_json(os.path.join(d, "words.json"))
    if words is None:
        fail(f"no words.json in {d}: run listen (or catchup) first")
    picks = read_json(picks_path)
    out_dir = os.path.join(d, "shorts")
    os.makedirs(out_dir, exist_ok=True)
    first = 1 + len([f for f in os.listdir(out_dir) if f.endswith(".mp4")])
    made = [cut_one(ff, src, d, words, p, first + i, layout, out_dir) for i, p in enumerate(picks)]
    with open(os.path.join(out_dir, "posts.txt"), "a", encoding="utf-8") as fh:
        fh.write("\n".join(m.pop("post") for m in made) + "\n")
    print(json.dumps({"shorts": made, "folder": out_dir, "seconds_taken": round(time.time() - t0)}, indent=1))


def main(a: list[str]) -> None:
    def opt(k: str, dflt: str) -> str:
        return a[a.index(k) + 1] if k in a else dflt

    if len(a) >= 2 and a[0] == "listen":
        listen(a[1], opt("--model", "small"))
    elif len(a) >= 2 and a[0] == "live":
        live(a[1], int(opt("--segment", str(SEGMENT_DEFAULT))), float(opt("--max-hours", str(MAX_HOURS_DEFAULT))))
    elif len(a) >= 2 and a[0] == "catchup":
        catchup(a[1], opt("--model", "small"))
    elif len(a) >= 3 and a[0] == "cut":
        cut(a[1], a[2], opt("--layout", "blur"))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
