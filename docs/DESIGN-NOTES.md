# Profile design notes

This profile reads as one page inside GitHub's own layout. A panoramic image opens the page. The name, introduction and language switch share a single line of navigation below the artwork. Five equal project rows lead directly to their repositories. Each row has a distinct illustration, a title, a sentence and an arrow. Activity data follows the project list. Guides, downloads and the engineering notes live in two native disclosure sections.

## Cover

The two local panoramas in [assets/profile/art](../assets/profile/art/) are UI-free versions reconstructed from screenshots of the [OpenDesign studio backgrounds](https://open-design.ai/zh/#top). The first uses sky blue, apricot and coral brushwork. The second shows a film wall. They crossfade over 20 seconds. The static cover shows the brushwork. The wide view keeps the 2.35:1 composition and the narrow view keeps the focal point in the centre. Only the cover embeds these images.

## Layout and type

The project illustrations are drawn on a common 120-unit grid in [project_marks.py](../scripts/project_marks.py). All rows use the same baselines and margins. A short version of each description fits the phone view. The project name, description and release status also appear in the image alternative text. Links and text in the two disclosures remain selectable.

[Manrope](https://github.com/google/fonts/tree/main/ofl/manrope) and [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc) provide the display glyphs. The checked-in [lettering.json](../assets/profile/art/lettering.json) contains a small set of paths and advances on a 1,000-unit grid. See the [font licenses](../assets/profile/art/OFL.txt). There is no external font request.

| Element | Light | Dark |
| --- | --- | --- |
| Paper | `#FFFFFF` | `#0D1117` |
| Primary type | `#132433` | `#F0F6FC` |
| Secondary type | `#526376` | `#B6C5D3` |
| Action | `#1069B5` | `#79C3FF` |
| Rule | `#E4EAF0` | `#2E3B47` |

## Rendering

The SVGs select the palette with `prefers-color-scheme`. GitHub's native `picture` support handles narrow layouts and reduced motion. The static and animated variants have matching view boxes. The contribution animation and the static calendar use the same area. The [maintenance guide](PROFILE-SETUP.md) covers reproduction and data updates.
