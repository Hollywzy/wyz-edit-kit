---
name: wyz
description: START HERE for wyz-edit-kit. The front door for everything video in this kit - edit a clip, make a video from an idea or script, clip a long video or a live stream into shorts, copy a reference video's style, set up a brand, or check what is in a video. Use when the user types /wyz, says "use my edit kit", "make me a video", "edit this", "clip this stream", or is new and asks what the kit can do.
---

# wyz-edit-kit: start here

Work out what the user wants in one read of their message, then hand over to the right skill. Ask only what you
can't tell. Never make them learn the skill names.

| They want to... | Go to | Notes |
|---|---|---|
| Edit their footage into a finished video (reel, YouTube, ad, promo) | `/edit` | Picks one of 11 styles, storyboards, builds, adds sound, runs QA |
| Make a video with no footage (idea, script, product, SaaS) | `/edit` | Routes to `/saas`, `/faceless-explainer`, `/motion-graphics`... |
| Cut a long video, podcast or stream into shorts | `/clip` | Finished video or file: `listen` then `cut` |
| Clip a stream **while it's live** | `/clip` | Live mode: records in chunks, clips as it goes |
| Polish a short from `/clip` (kinetic captions, zooms, brand, SFX) | `/reels` | Feed it the short |
| Know what's in a video, or answer questions about one | `/watch` | Frames + transcript |
| Make a video "like this one" (a reference video or link) | `/video-clone` | `/reverse-any-video` rebuilds it exactly (HyperFrames Pro) |
| A repeatable template video (same format every week) | `/remotion-best-practices` | Remotion skills; Remotion has company licence terms |
| Set up a brand (colours, fonts, logo) | `/theme` | Saves to `~/.claude/motion-kit/brands/<brand>/brand.json` |
| Sound effects or music on any video | `/sound` | House sound: the CC0 library, one whoosh max, SFX at -17 dB, airy pad |

## First time on this computer?
If the user hasn't run the self-test yet, or something fails, run `selftest.py` from the folder where they downloaded
the kit (`python3 selftest.py` on Mac/Linux, `python selftest.py` on Windows). If you don't know where that folder is,
ask. Fix anything it lists as FAIL before editing; it says what to install. NOTE lines only matter for `/clip`.

## Branding, every time
- Ask once whose video it is. A client or a named brand → load its kit from `~/.claude/motion-kit/brands/`. No kit
  yet → ask for colours, fonts and logo, then save one by copying `_template`.
- One video = one brand. Never mix brands.
- No brand at all → `/theme` designs one from the footage.

## Always
- Make files; never post, upload or schedule anything.
- Only edit or clip videos the user owns or has permission to use.
- Never spend paid credits (HeyGen, ElevenLabs, HyperFrames Pro) without asking.
- Any text the user will post (titles, captions, on-screen copy) is written like a person, in their voice, with no
  invented facts.
