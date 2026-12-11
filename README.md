# wyz-edit-kit

Edit videos by talking to Claude. Drop in a clip, a script or just an idea, and Claude Code builds a finished,
branded video: Reels, TikToks, Shorts, YouTube edits, ads, product promos and explainers. It can also cut a long
video or a live stream into ready-to-post shorts while you're still streaming.

You don't need to know how to edit or code. You type what you want, look at the preview, say what to change.

## What's in it

- 11 editing styles plus 8 special looks (anime, pixel art, whiteboard, paper cut-out and more). Full list with
  what each one looks like: [STYLES.md](STYLES.md).
- Brand kits. Save your colours, fonts and logo once and every video uses them. One folder per brand or client.
- Clipping, for finished videos and live streams on Twitch, YouTube and Kick: [CLIPPING.md](CLIPPING.md).
- A sound library of 84 real CC0 sound effects (UI pops, coin clinks, clicks, soft thuds) and an airy music-bed
  generator. Free to use in anything: [motion-kit/sfx](motion-kit/sfx/README.md).
- Watch: Claude can look at any video (frames + transcript) and answer questions about it.
- QA before delivery: format, loudness, sound sync and a frame-by-frame check.
- HyperFrames and Remotion skills, the two engines that render the videos.

## Install

You need [Claude Code](https://claude.com/claude-code) on a paid Claude plan (Pro or Max). The desktop app's Code
tab or the terminal both work.

Easiest: open Claude Code in any folder and type:

```text
Install https://github.com/Hollywzy/wyz-edit-kit for me: clone it, run its installer, then run its self-test.
```

By hand:

```bash
git clone https://github.com/Hollywzy/wyz-edit-kit.git
cd wyz-edit-kit
bash install.sh
python3 selftest.py
```

On a Mac you can also double-click `1. Install (Mac).command`, then `2. Self-test (Mac).command`. On Windows use the
two `.bat` files. The first time, macOS may block them: right-click, Open, Open.

The self-test renders a short test video with sound. When it says `ALL PASSED`, you're ready. If something fails, it
tells you what to install.

The installer backs up any skill you already have with the same name (to `~/.claude/skills-backup/`), and it never
overwrites your brand kits or sounds you've added.

### What your computer needs

| For | Install |
|---|---|
| Everything | [Node.js 22+](https://nodejs.org) (LTS), FFmpeg, Python 3.9+ with `pip install pillow numpy` |
| `/clip` | `pip install faster-whisper`, yt-dlp for links and live streams, FFmpeg with libass for captions |
| `/watch` | Python 3.10+ |

On a Mac with [Homebrew](https://brew.sh): `brew install node ffmpeg-full yt-dlp`, then
`python3 -m pip install pillow numpy faster-whisper`. On Windows: `winget install ffmpeg` and `winget install yt-dlp.yt-dlp`,
plus Python from python.org.

## Use it

Close and reopen Claude Code after installing, then start with `/wyz`. A few examples:

```text
/wyz edit ~/Downloads/myclip.mp4 as a reel
/wyz make a 20 second launch video for my app "Flowly", 16:9
/wyz YouTube edit of interview.mp4 with a lower third and chapter titles
/wyz clip this podcast into 6 shorts: ~/Videos/ep12.mp4
/wyz clip my stream live: https://www.twitch.tv/yourchannel
/wyz make something in the style of this video: <link>
```

Claude asks a few questions (style, format, brand), shows a storyboard, builds the edit, adds sound and checks it
before handing you the MP4. One change per message works best, and render last because rendering takes time.

### Your brand

Copy `~/.claude/motion-kit/brands/_template` to a new folder named after the brand, and fill in `brand.json` with
the colours, fonts and logo. Or just tell Claude "set up my brand" and give it your logo. For client work, every
video uses that client's kit and nothing else.

## The skills

| Command | What it does |
|---|---|
| `/wyz` | Start here. Works out what you want and hands it to the right skill |
| `/edit` | The full editing pipeline: style, theme, storyboard, build, sound, QA |
| `/clip` | Long video or live stream into captioned 9:16 shorts |
| `/reels`, `/youtube`, `/saas` | 9:16 edits, 16:9 YouTube edits, prompt-only product promos |
| `/theme` | Colours, fonts and cards, from your brand kit or designed from the footage |
| `/sound` | Sound effects on the exact frame, music bed, voice clean-up, final mix |
| `/qa` | Final check before you post |
| `/watch` | Look inside a video and answer questions about it |
| `/video-clone` | Copy the look of a reference video |
| `/fx` | The effects library the editing skills build with |

There are about 50 skills in total. The rest (special looks, transitions, captions, 3D, shaders, music videos,
slides) get picked for you when a video needs them. [STYLES.md](STYLES.md) lists them by what they make.

Two HyperFrames skills, `/reverse-any-video` and `/style-sampling`, need a paid HyperFrames Pro plan. `/vox-director`
uses a paid API. Claude asks before spending anything.

## Good to know

- Everything runs on your computer. Nothing is posted or uploaded for you.
- Only edit or clip videos you own or have permission to use.
- Fonts are free fonts and the sound effects are CC0, so finished videos are safe to post.
- Remotion is free for individuals and teams of up to 3. Bigger companies need a licence: [remotion.dev/license](https://remotion.dev/license).

## Credits

Built on the Edit Kit by Sahil Sharma (MIT) and on [HyperFrames](https://github.com/heygen-com/hyperframes) by
HeyGen (Apache 2.0), with skills from other open-source projects, [Watch](https://github.com/bradautomates/claude-video)
by Bradley Bonanno (MIT), and Remotion's skills, which the installer downloads from
[remotion-dev/skills](https://github.com/remotion-dev/skills). Sound effects are CC0 from Freesound via Openverse.
Every author and licence is listed in [CREDITS.md](CREDITS.md) and the `licenses` folder.

Style names like "Vox", "Ali Abdaal" and "Gadzhi" describe a look. This kit isn't affiliated with those creators.
