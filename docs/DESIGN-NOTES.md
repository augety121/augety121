# Studio layout

The profile is a single illustrated scene with seven working links. The language control is in the top right. The centred name and one-line introduction lead to MCP State Twin, the featured repository. Four smaller links use angled photographs. The final link opens all public repositories. The activity strip and the contribution calendar sit below the illustration.

## Artwork and themes

The local [sky](../assets/profile/art/design.jpg) and [film wall](../assets/profile/art/motion.jpg) are the owner's two selected, UI-free reconstructions of the [OpenDesign studio backgrounds](https://open-design.ai/zh/#top). They were made from the supplied screenshots. Light colour schemes show the sky and dark lettering. Dark schemes show the film wall and white lettering. The project buttons keep their light paper surface in both. The artwork follows the colour scheme in both languages.

The four photographic details use OpenDesign's [design](https://open-design.ai/_astro/core/card-branding-sky.CkD9Z_H_.webp), [social](https://open-design.ai/_astro/core/card-social.C1tTT1ES.webp), [image](https://open-design.ai/_astro/core/card-image.A9u97J5J.webp) and [video](https://open-design.ai/_astro/core/card-video.CAwvdHf4.webp) thumbnails. Their original rights remain with their respective owners. The small local copies are embedded in the SVG files so the profile makes no requests to OpenDesign.

## Link geometry

For each language, viewport and motion preference, all eight pictures share one `hero-scene` file. Each fragment such as `#twin` selects an SVG `view` with its own crop and intrinsic aspect ratio. Leave the root width and height unset. The unfragmented image shows the complete scene. Individual files remain in the `img` elements for clients that ignore picture sources.

Each link in the README is a normal GitHub anchor. It wraps a responsive picture covering the corresponding part of the illustration. The desktop scene is 1200 × 752 and the phone scene is 720 × 1160. The four smaller projects occupy two rows with two half-width images on each row. Keep the links in a pair adjacent. A space or line break between them can move the second image to the next line. The source images use the same crop for every link in a row. The clips round only the outside corners.

The [optional preparation script](../scripts/pack_profile_art.cjs) crops the two backgrounds and encodes the detail photographs into [studio.json](../assets/profile/art/studio.json). Rebuild the pack only after changing the art or the link boundaries. With Node.js and Sharp available, run `node scripts/pack_profile_art.cjs /path/to/Cards`. The source folder should contain the four WebP thumbnails named in the script. Daily builds read the checked-in pack with Python alone.

## Lettering and motion

[DM Serif Text](https://github.com/google/fonts/tree/main/ofl/dmseriftext) draws the name. [Manrope](https://github.com/google/fonts/tree/main/ofl/manrope) and [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc) draw the labels. The repository holds the [letter outlines](../assets/profile/art/lettering.json) and [font licences](../assets/profile/art/OFL.txt). A thin glint moves past the name, followed by small accents in the links. The static variants keep the same layout in both colour schemes. Each link has alternative text, and the two disclosures contain selectable descriptions and direct documentation links.

See the [maintenance guide](PROFILE-SETUP.md) for the build and manual checks.
