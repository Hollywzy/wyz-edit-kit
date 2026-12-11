# Clipping long videos and live streams

`/clip` turns a long video into vertical shorts (1080×1920) with burned-in captions, a title at the top, and a
`posts.txt` with a caption for each one. Claude reads the transcript and picks the moments; your computer does the
recording and cutting. Nothing is uploaded or posted.

Only clip videos you own or have permission to clip (your own streams, a creator's clipping programme, public-domain
footage).

## Finished videos

Works with a local file, a VOD, or a YouTube link.

```text
/clip ~/Downloads/podcast-ep12.mp4
/clip https://www.youtube.com/watch?v=...  give me 5 clips under 40 seconds
```

What happens:
1. `clip.py listen` transcribes it (for a link, it downloads it first).
2. Claude reads the transcript and picks the moments: a hook in the first sentence, one idea, a payoff, 20-60 s.
3. `clip.py cut` renders each short and writes `posts.txt`.

## Live streams

Works with anything yt-dlp can open live: Twitch, YouTube Live, Kick and more.

```text
/clip clip my stream live: https://www.twitch.tv/yourchannel
```

What happens:
1. `clip.py live` records the stream in 5-minute chunks in the background.
2. Every 10-15 minutes (or when you ask "anything good yet?"), `clip.py catchup` transcribes the finished chunks and
   Claude picks and cuts the best new moments, so clips come out while you're still streaming.
3. When the stream ends, Claude does a final pass over the whole thing.

Say "stop recording" any time. Recording also stops on its own when the stream ends or after 8 hours.

Live recordings take about 1 GB per hour at 1080p. Claude offers to delete the raw chunks once you have your clips.

## Layouts

- **Default:** the whole picture over a blurred copy of itself. Safe for gameplay, screen shares and wide shots.
- **Crop** (`--layout crop`): fills the frame. Best when one person stays in the middle.

## Make the shorts fancier

Hand any short to `/reels` for kinetic captions, zooms, brand colours and sound effects.

## Running it yourself

```bash
python3 ~/.claude/skills/clip/clip.py listen video.mp4
python3 ~/.claude/skills/clip/clip.py cut video.mp4 clip_work/video/picks.json --layout crop

python3 ~/.claude/skills/clip/clip.py live https://www.twitch.tv/yourchannel --segment 300
python3 ~/.claude/skills/clip/clip.py catchup clip_work/live-yourchannel-20261211-2000
python3 ~/.claude/skills/clip/clip.py cut clip_work/live-yourchannel-20261211-2000 picks-01.json
```

`picks.json` is a list: `[{"start": 754.2, "end": 801.5, "title": "Why I quit my job", "caption": "..."}]`.

## Needs

- ffmpeg with libass to burn captions. Mac: `brew install ffmpeg-full` (the script finds it on its own).
- `python3 -m pip install faster-whisper`
- yt-dlp for links and live streams: `brew install yt-dlp`. If a stream link stops working, update yt-dlp first.
