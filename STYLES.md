# Styles

Every style here is a look Claude can build for you. You don't have to remember the names. Describe your video
and `/wyz` (or `/edit`) recommends one. If you have a brand, the style only sets motion and pacing; your colours,
fonts and logo always win.

To ask for one directly, name it: `/edit make this a Podcast Clip reel`.

## The 11 main styles

| # | Style | Best for | What it looks like | Pace |
|---|---|---|---|---|
| 1 | Creator Explainer | You talking to camera on YouTube | Graphite stage, warm white text, one accent colour taken from your room. Big key words, soft zooms on the lines that matter. | A designed beat every 1-3 sentences |
| 2 | SaaS / Tech Product | App launches, product promos, no footage needed | Glass UI cards, 3D dashboards, prompt bars, counters, logo orbit. Dark Neon or Clean Glass. | Every UI move gets a beat |
| 3 | Motion Graphics Explainer | Explaining an idea with no face on screen | Black or paper background with a grid, kinetic headlines, floating cards, colour flash cuts | A change every 1.2-2 s |
| 4 | Vox Explainer | History, news, "how did this happen" topics | Paper background, yellow and red, archival cut-outs on circles, maps, highlighter on documents | Ken Burns on stills, fast montages |
| 5 | Ali Abdaal Clean | Education, productivity, calm tips | Bright room, pastel cards, serif titles, numbered lists building up | A cut every 3-3.5 s |
| 6 | Real Estate | Agents, property tours, launches | Giant words behind the agent (SOLD), price counters, location pins, "actual shot" tags | Smooth gimbal pace |
| 7 | Construction / Trades | Builders, renovations, contractors | Timelapse with a DAY 01 → DAY 90 counter, measurement lines snapping onto walls, before/after slider | Speed ramps |
| 8 | Gadzhi Cinematic | Business, luxury, agency offers | Black with oxblood or navy vignette, chrome type, gold key words, floating proof screenshots | A cut every 2.5-3 s, long hold on the offer |
| 9 | Bold Impact | Motivation, business tips, hooks | Dark grade, yellow and red, heavy italic caps, zoom on every cut, emoji pops | A cut every 2-2.5 s |
| 10 | Podcast Clip | Two-mic conversations | Near black, lime glow on numbers, host in caps and guest in lowercase, speaker name tags, quote cards | Cut on the speaker, every 1.5-3 s |
| 11 | Finance / Money | Money, investing, stats | Dark Neon base, graphs drawing on, % chips (green up, red down), money counters, comparison bars | Fast, data-led |

### Sub-looks inside them

- Real Estate: Agent Story, Luxury Walkthrough, Project Launch Ad
- Construction: Project Progress, Contractor Talk, Renovation Before/After
- YouTube edits: Creator Light Studio (tutorials and reviews: you in a rounded box, your screen beside you), Clean Talking Head (graded footage, dark glass side cards), Documentary Collage (paper texture, black-and-white cut-outs, poster grids)
- SaaS promos: Dark Neon (default), Clean SaaS Glass, Crimson Brand Punch, Character Explainer (a simple mascot that anchors each scene)

## Special looks

Made entirely in code, frame by frame. Good for ads, stories and anything that should stand out from talking heads.

| Look | Command | What you get |
|---|---|---|
| Anime | `/anime-cel` | TV-anime style: cel shading, big eyes, sweat drops and speed lines, painted skies |
| Pixel art | `/pixel-art` | Modern indie-game look, parallax scenes, RPG dialogue boxes |
| Whiteboard | `/whiteboard` | A hand drawing the story with a marker, handwritten text, doodle characters |
| Paper cut-out | `/paper-cutout` | Stop-motion paper puppets on a table under a warm lamp |
| Crayon storybook | `/crayon-storybook` | Children's picture book in crayon and coloured pencil, page turns |
| Painted | `/painted-animation` | Watercolour and ink cartoon |
| 3D product | `/blender-product-film` | Premium Blender product film: dark studio, rim light, glass and metal (needs Blender) |
| Vox collage | `/vox-director` | Narrated paper-collage explainer from one topic (uses a paid API, asks first) |

## Copy a style you saw

| You have | Command |
|---|---|
| A reference video or link and want something "like this" | `/video-clone` |
| A video you want rebuilt as an editable project | `/reverse-any-video` (HyperFrames Pro) |
| A proven series format (collage, finance, science, 3D brand, true crime) | `/style-sampling` (HyperFrames Pro) |

## Clips from long videos and streams

`/clip` cuts a long video into 9:16 shorts with burned-in captions and a title. It works on a finished video
(file, VOD, YouTube) or on a stream while it's live (Twitch, YouTube, Kick). Then `/reels` can dress up any
short in one of the styles above. See [CLIPPING.md](CLIPPING.md).

## Sound, in every style

The house sound is the same everywhere: real CC0 sound effects matched to each graphic (UI pops, coin clinks,
clicks, soft thuds) at about -17 dB, one whoosh per video at most, and a slow airy pad under the voice with no drums
or plucked notes. See [motion-kit/sfx](motion-kit/sfx/README.md).
