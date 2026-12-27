# Studio layout

The profile is a single illustrated scene with seven working links. The language control is in the top right. The centred name and one-line introduction lead to MCP State Twin, the featured repository. Four smaller links use angled photographs. The final link opens all public repositories. The activity strip and the contribution calendar sit below the illustration.

## Artwork and themes

The local [sky](../assets/profile/art/design.jpg) and [film wall](../assets/profile/art/motion.jpg) are the owner's two selected, UI-free reconstructions of the [OpenDesign studio backgrounds](https://open-design.ai/zh/#top). They were made from the supplied screenshots. Light colour schemes show the sky and dark lettering. Dark schemes show the film wall and white lettering. The project buttons keep their light paper surface in both. The artwork follows the colour scheme in both languages.

The four photographic details use OpenDesign's [design](https://open-design.ai/_astro/core/card-branding-sky.CkD9Z_H_.webp), [social](https://open-design.ai/_astro/core/card-social.C1tTT1ES.webp), [image](https://open-design.ai/_astro/core/card-image.A9u97J5J.webp) and [video](https://open-design.ai/_astro/core/card-video.CAwvdHf4.webp) thumbnails. Their original rights remain with their respective owners. The small local copies are embedded in the SVG files so the profile makes no requests to OpenDesign.

## Link geometry

For each language, viewport and motion preference, the eight parts of the header and the illustrations in the two disclosures share one `hero-scene` file. Each fragment such as `#twin` selects an SVG `view` with its own crop and intrinsic aspect ratio. Leave the root width and height unset. Opening the unfragmented image shows just the complete header. Clients that ignore picture sources use individual header files.

The activity strip and calendar share a second file. The default view of `contribution` shows the calendar, while `#stats` selects the figures from the same data refresh. Generating these together lets daily updates leave the artwork alone. Run the framing script after changing any statistics files.

Each link in the README is a normal GitHub anchor. It wraps a responsive picture covering the corresponding part of the illustration. The desktop scene is 1200 × 752 and the phone scene is 720 × 1160. The four smaller projects occupy two rows with two half-width images on each row. Keep the links in a pair adjacent. A space or line break between them can move the second image to the next line. The source images use the same crop for every link in a row. The clips round only the outside corners.

## Project guides and notes

The first disclosure pairs each project's miniature cover with a primary action. Source links and supporting documents stay in the README. Below 390 px the cover leaves room for text. Below 360 px the actions use icons and retain their accessible names. The second disclosure uses the [issue-tracker example](https://github.com/augety121/MCP-State-Twin#快速开始). Both branches start from one open issue. Creating another leaves two open, while closing the original leaves none.

The heading strips use the video, game, marketing and image backgrounds from [OpenDesign](https://open-design.ai/zh/#top). The five book covers use the matching thumbnails, including [Motion](https://open-design.ai/_astro/core/card-motion-portal.DNeXB-T8.webp). Their original rights remain with their respective owners.

The [optional preparation script](../scripts/pack_profile_art.cjs) stores the header in [studio.json](../assets/profile/art/studio.json) and the smaller crops in [reading.json](../assets/profile/art/reading.json). With Node.js and Sharp available, run `node scripts/pack_profile_art.cjs /path/to/Cards`. The WebP files named in the script live in sibling folders named `Cards` and `Backgrounds`. Use `--reading-only` to refresh just the disclosures. Daily builds use the existing packs and Python alone.

## Lettering and motion

[DM Serif Text](https://github.com/google/fonts/tree/main/ofl/dmseriftext) draws the name. [Manrope](https://github.com/google/fonts/tree/main/ofl/manrope) and [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc) draw the labels. The repository holds the [letter outlines](../assets/profile/art/lettering.json) and [font licences](../assets/profile/art/OFL.txt). A thin glint moves past the name, followed by small accents in the links. The static variants keep the same layout in both colour schemes. Each link has alternative text, and the two disclosures contain selectable descriptions and direct documentation links.

See the [maintenance guide](PROFILE-SETUP.md) for the build and manual checks.
