---
name: clip
description: Turn a long video or a stream (podcast, Twitch/YouTube/Kick stream, webinar, interview) into ready-to-post vertical shorts with captions and titles. Works on finished videos (local file, VOD, YouTube link) and on streams while they are still live. Use when the user says "clip this", "/clip", "clip my stream", "clip it live", or gives a long video and wants shorts, Reels or TikToks.
---

# Clip: one long video or live stream in, ready-to-post shorts out

You pick the moments. `clip.py` (next to this file, call it as `python3 <this folder>/clip.py`) does the machine jobs on the user's own computer: it records, listens and cuts. Nothing is uploaded and nothing is posted.

## Before you start
1. **Permission.** Only clip a video the user owns or is allowed to clip (their own content, a creator's clipping programme, public-domain footage). If that is not clear, ask once.
2. **Tools.** Check `ffmpeg -version`, `yt-dlp --version` (links only) and `python3 -c "import faster_whisper"`. If one is missing, tell the user what you will install, wait for a yes, then install it:
   - ffmpeg: `brew install ffmpeg-full` (Mac, includes caption burning), `winget install ffmpeg` (Windows), `sudo apt install ffmpeg` (Linux)
   - yt-dlp: `brew install yt-dlp` (Mac) or `python3 -m pip install -U yt-dlp`. Streams change often: if a link fails, update yt-dlp first.
   - `python3 -m pip install faster-whisper`
   `clip.py` finds an ffmpeg that can burn captions by itself; if none can, it says exactly what to install.
3. **Finished or live?** A file, a VOD or a stream that already ended → **Finished**. A stream that is on right now and the user wants clips during it → **Live**.

## Finished video
1. **Listen.** `python3 clip.py listen "<video file or link>"`. It prints the folder it made. Read the whole `transcript.txt` there. Every line starts with its start and end time in seconds, like `[754.2-761.8]`.
2. **Pick the moments** (see below), write `picks.json` in that folder.
3. **Cut.** `python3 clip.py cut "<video file>" "<folder>/picks.json"`. (For a link, the downloaded file is the `video` path that `listen` printed.)

## Live stream
1. **Record.** Start `python3 clip.py live "<stream link>"` as a background job (it runs until the stream ends; default chunks of 300 s, stop after `--max-hours 8`). The first line it prints is the folder. Tell the user: recording has started, and they can stop it any time by saying so (you create an empty file called `STOP` in the folder).
2. **Catch up.** Every 10 to 15 minutes, or when the user asks "anything good yet?", run `python3 clip.py catchup "<folder>"`. It transcribes the chunks that are finished and adds them to `transcript.txt`, with times counted from the start of the recording. Read only the new lines.
3. **Pick and cut as you go.** Write each round's picks to a new file (`picks-01.json`, `picks-02.json`...) and run `python3 clip.py cut "<folder>" "<folder>/picks-NN.json"`. Shorts are numbered on from the ones already made, so nothing is overwritten. A moment that runs past the newest transcribed line waits for the next catch-up.
4. **When the stream ends** (the background job finishes, or `recording.json` says `"status": "ended"`), run `catchup` one last time and do a final pick over the whole transcript, skipping moments you already cut.
5. If `live` fails with "could not open the stream", the stream is offline, private, or yt-dlp is out of date. Say which, in one line.

## Picking the moments (8 unless the user asks for another number; live: 1 to 3 per catch-up)
A moment is worth posting when:
- its first sentence makes sense to a stranger and makes them want the next one (a question, a surprising claim, a number, a story starting, a big reaction);
- it holds one idea and reaches a payoff (the answer, the punchline, the lesson, the result);
- it runs 20 to 60 seconds, and starts and ends on a full sentence. Use the line times; never cut mid-sentence;
- it does not need anything said earlier to be understood.
Skip intros, "starting soon" screens, housekeeping, sponsor reads, ad breaks and "thanks for watching". Do not pick two moments that make the same point.

`picks.json` is a list, best first, each with `start`, `end` (seconds), `title` (up to 8 words, plain, what the viewer gets; shown at the top of the short) and `caption` (one or two sentences to post with it, no hashtags unless asked). Titles and captions are copy the user posts: write them like a person, in the user's voice, and never invent facts that were not said.

## Layout
Default keeps the whole picture over a blurred copy of itself (safe for gameplay, screens and wide shots). Add `--layout crop` when one person stays in the middle of the frame.

## Report
A short table: file, title, where it starts in the original, length, and one line on why it should hold. Say where the files and `posts.txt` are. Offer to re-cut any clip (earlier, later, shorter, new title). For more polish (kinetic captions, zooms, brand colours, sound effects), hand a short to `/reels`.

## Rules
- Never post, upload or schedule anything. You make files; the user posts.
- If the transcript is in another language, write titles and captions in that language.
- If a step fails, show the error in one line and fix it; do not start over.
- Long live recordings use disk space (about 1 GB per hour at 1080p). Say so before a long recording, and offer to delete the `segments` folder once the user has their clips.
