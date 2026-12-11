# Credits

wyz-edit-kit is put together by Hollywzy (wyz). It bundles other people's open-source work, each under its own
licence, plus a few parts made for this kit.

## Made for wyz-edit-kit (MIT, see `LICENSE`)

- `wyz` (the front-door skill), the live-stream mode in `clip`, `motion-kit/sfx/scripts/sfx_tools.py`, the house-sound
  section of `sound`, the installers, the extra self-test checks, and the docs (README, STYLES, CLIPPING).
- `clip` is based on the Signal Service clip script, shared as free to use and change.

## Edit Kit core

The core of the Edit Kit (`edit`, `director`, `reels`, `youtube`,
`saas`, `fx`, `theme`, `sound`, `qa`, the original installers and the self-test)
is by Sahil Sharma, MIT licence (see `LICENSE`). `sound` and `embedded-captions` were changed for this kit (house
sound rules; Parakeet as the default transcription engine).

## Other bundled skills

The extra skills below are open-source work by other people. They keep their original skill names; for this kit
the links between skills were updated and some were lightly adapted. They stay under their original licences,
copied in the `licenses` folder. Thank you to every author.

| Skills in this kit | Original project | Author | Licence |
|---|---|---|---|
| captions-overlay, cut-the-curve, embedded-captions, faceless-explainer, figma, general-video, motion-doctrine, motion-graphics, music-to-video, oversized-cursor, pr-to-video, product-launch-video, remotion-to-hyperframes, seam-craft, slideshow, talking-head-recut | [HyperFrames](https://github.com/heygen-com/hyperframes) | HeyGen | Apache 2.0 (`licenses/hyperframes-APACHE-2.0.txt`) |
| talking-head-recut (design system) | [vtake-skills](https://github.com/notedit/vtake-skills) | notedit | MIT (notice kept in the skill's `NOTICE.md`) |
| anime-cel, blender-product-film, crayon-storybook, paper-cutout, pixel-art, video-clone, whiteboard | ReelMimic | ReelMimic contributors | MIT (`licenses/reelmimic-MIT.txt`) |
| particle-system, shader-glsl, threejs-animation | webgl-animation-skills | iart.ai | MIT (`licenses/webgl-animation-skills-MIT.txt`) |
| ffmpeg | [claude-code-video-toolkit](https://github.com/digitalsamba/claude-code-video-toolkit) | Digital Samba | MIT (`licenses/claude-code-video-toolkit-MIT.txt`) |
| frontend-design | frontend-design skill | Anthropic | Apache 2.0 (`licenses/frontend-design-APACHE-2.0.txt`) |
| painted-animation | painted-animation | tuzhechen2005, portions John Heibel | MIT (`licenses/painted-animation-MIT.txt`) |
| video-shotcraft | [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | Vincentwei1021 | Apache 2.0 (`licenses/video-shotcraft-APACHE-2.0.txt`) |
| hyperframes, hyperframes-cli, hyperframes-registry, media-use, reverse-any-video, style-sampling | [HyperFrames](https://github.com/heygen-com/hyperframes) | HeyGen | Apache 2.0 (`licenses/hyperframes-APACHE-2.0.txt`). reverse-any-video and style-sampling need a HyperFrames Pro plan |
| watch | [claude-video](https://github.com/bradautomates/claude-video) | Bradley Bonanno | MIT (`licenses/claude-video-watch-MIT.txt`) |
| vox-director | [vox-director](https://github.com/Alisa0808/vox-director) | Alisa Qian | MIT (`licenses/vox-director-MIT.txt`) |

Also built on [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache 2.0) and GSAP. Style names like
"Vox", "Ali Abdaal" and "Gadzhi" describe a look; this kit is inspired by, not affiliated with, those creators.

## Not bundled, installed from the source

The Remotion skills (`remotion-*`) have no licence file in [remotion-dev/skills](https://github.com/remotion-dev/skills),
so they are not copied into this repo. The installer downloads them from Remotion's repo with `npx skills add`.
Remotion itself has its own licence terms for companies: [remotion.dev/license](https://remotion.dev/license).

## Sound effects

All CC0 (public domain), from Freesound via Openverse. Creators: DesignDean, bajko, brunoboselli, Legnalegna55,
Whiplaff, lipalearning, tgfcoder. Details per sound in `motion-kit/sfx/sfx_openverse/licenses.json`.
