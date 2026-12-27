# Profile design notes

The profile opens with a blue panorama and one short introduction. The two links in that sentence take the reader to the corresponding projects. The main projects have wide covers. The three job tools use smaller illustrations with selectable text and direct links to documentation or downloads.

## Artwork and typography

The two panoramas in [assets/profile/art](../assets/profile/art/) are the selected, UI-free versions reconstructed from screenshots of the [OpenDesign studio backgrounds](https://open-design.ai/zh/#top). The Motion image shows a film wall. The Design image uses sky blue, apricot and coral brushwork. The SVGs embed local JPEG copies, so opening the profile does not make requests to OpenDesign.

The hero crossfades over 18 seconds. Each project uses a detail from one panorama. The text sits on a solid surface fading into the image. The footer uses a lighter crop of the brushwork. No project information depends on an animation.

The three display titles use outlined [Instrument Serif](https://github.com/google/fonts/tree/main/ofl/instrumentserif) lettering. Regular letters and italic numerals share a 1,000-unit baseline grid. The font's [SIL Open Font License](../assets/profile/art/OFL.txt) is included. The paths and advance widths in `lettering.json` are inputs to the renderer. A new display title needs an outline and a matching accessible label. Other labels use system fonts.

| Element | Colour |
| --- | --- |
| Text and secondary text | `#102E47`, `#38526A` |
| Project surfaces | `#E9F5FC`, `#FFF1E4` |
| Links inside illustrations and diagram lines | `#075D9A`, `#006973` |
| Warm accent | `#904023` |

## Rendering

The two READMEs use GitHub's native links and disclosure controls. The narrow version recomposes the artwork and stacks diagram labels. Each `picture` selects the static narrow variant first when the reader prefers reduced motion on a small screen. Static and animated layouts have identical view boxes.

Run the commands in [PROFILE-SETUP.md](PROFILE-SETUP.md) after an edit. Generating the visual assets uses the Python standard library. Real statistics and the contribution animation have a separate update workflow.
