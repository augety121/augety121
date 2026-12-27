// Optional source preparation. The scheduled Python build reads the checked-in crops.
const fs = require('node:fs/promises')
const path = require('node:path')
const sharp = require('sharp')

const art = path.resolve(__dirname, '../assets/profile/art')
const cards = process.argv[2]
const layouts = {
  desktop: { width: 1200, heights: [82, 244, 436, 540, 644, 752] },
  mobile: { width: 720, heights: [118, 382, 658, 790, 920, 1160] }
}
const pictures = {
  hashmm: '01-design-sky', autumn: '04-marketing',
  applykit: '05-image', resume: '06-video'
}

// Keep only the small panoramic crops and covers used by the README.
async function packReading() {
  const backgrounds = path.resolve(cards, '../Backgrounds')
  const panels = { panoramas: {}, books: {} }
  for (const [key, file, centre] of [
    ['hills', '06-video', .72], ['arcade', '03-game-arcade', .69],
    ['walk', '04-marketing', .54], ['water', '05-image', .67]
  ]) {
    const picture = sharp(path.join(backgrounds, file + '.webp'))
    const { width, height } = await picture.metadata()
    const h = Math.round(width / 4.3)
    const data = await picture.extract({ left: 0, top: Math.round(height * centre - h / 2), width, height: h })
      .resize(860, 200).jpeg({ quality: 78, mozjpeg: true }).toBuffer()
    panels.panoramas[key] = data.toString('base64')
  }
  for (const [key, file] of Object.entries({ twin: '02-motion-portal', ...pictures })) {
    const data = await sharp(path.join(cards, file + '.webp')).resize(112, 140, { fit: 'cover' })
      .jpeg({ quality: 88, mozjpeg: true }).toBuffer()
    panels.books[key] = data.toString('base64')
  }
  await fs.writeFile(path.join(art, 'reading.json'), JSON.stringify(panels) + '\n')
}

async function pack() {
  if (!cards) throw new Error('Pass the Cards directory next to the Backgrounds directory.')
  await packReading()
  if (process.argv.includes('--reading-only')) return
  const output = { details: {} }
  for (const [project, name] of Object.entries(pictures)) {
    const data = await sharp(path.join(cards, name + '.webp'))
      .resize({ width: 300 })
      .jpeg({ quality: 88, mozjpeg: true })
      .toBuffer()
    output.details[project] = data.toString('base64')
  }
  for (const [variant, { width, heights }] of Object.entries(layouts)) {
    const height = heights.at(-1)
    const parts = {}
    let top = 0
    for (const [row, targets] of [['intro'], ['hero'], ['twin'], ['hashmm', 'autumn'], ['applykit', 'resume'], ['footer']].entries()) {
      const w = width / targets.length
      targets.forEach((key, column) => {
        parts[key] = { x: column * w, y: top, w, h: heights[row] - top }
      })
      top = heights[row]
    }
    output[variant] = { width, height, parts }
    for (const source of ['motion', 'design']) {
      // Resize once for the entire scene so adjacent links use identical crop coordinates.
      const frame = await sharp(path.join(art, source + '.jpg'))
        .resize(width, height, { fit: 'cover', position: 'centre' })
        .png().toBuffer()
      for (const tile of Object.values(parts)) {
        const data = await sharp(frame)
          .extract({ left: tile.x, top: tile.y, width: tile.w, height: tile.h })
          .jpeg({ quality: 91, chromaSubsampling: '4:4:4', mozjpeg: true })
          .toBuffer()
        tile[source] = data.toString('base64')
      }
    }
  }
  await fs.writeFile(path.join(art, 'studio.json'), JSON.stringify(output) + '\n')
}
pack().catch(error => {
  console.error(error)
  process.exitCode = 1
})
