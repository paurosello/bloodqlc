import { createCanvas, GlobalFonts, loadImage, Path2D } from '@napi-rs/canvas'
import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { execFileSync, spawn } from 'node:child_process'
import { once } from 'node:events'

const cwd = 'build/ranked'
mkdirSync(cwd, { recursive: true })
for (const file of ['schema.sql', 'sqlc.yaml']) {
  copyFileSync('../examples/authors/' + file, `${cwd}/${file}`)
}
const html = readFileSync('../site/index.html', 'utf8')
const example = html.match(/-- name: RankedBooks[\s\S]*?<\/section>/)[0]
  .replace(/<[^>]+>/g, '').replaceAll('&gt;', '>').replaceAll('&lt;', '<')
const sql = example.split(';')[0] + ';'
const call = example.match(/let params[\s\S]*?ranked_books\(params\)\?/)[0].split('\n')
writeFileSync(`${cwd}/query.sql`, sql + '\n')
execFileSync('../../../bloodqlc', ['generate'], { cwd })
const generated = readFileSync(`${cwd}/db/queries.blood`, 'utf8')

GlobalFonts.registerFromPath('../site/fonts/anton.ttf', 'Display')
GlobalFonts.registerFromPath('../site/fonts/plex.ttf', 'Code')
const canvas = createCanvas(1280, 960)
const g = canvas.getContext('2d')
const red = '#ff394a', paper = '#f3efe9'
function text(value, x, y, size, color = paper, font = 'Code') {
  g.font = `${size}px ${font}`
  g.fillStyle = color
  if (x + g.measureText(value).width > 1250) throw Error(value)
  g.fillText(value, x, y)
}
function clear() {
  g.globalAlpha = 1
  g.fillStyle = '#141212'
  g.fillRect(0, 0, 1280, 960)
}
clear()
text('▶  SQL → Typed Blood', 62, 100, 46, red)
g.drawImage(await loadImage('../site/stack.png'), 631, 105, 680, 680)
text('RANKED', 53, 408, 205, paper, 'Display')
text('BOOKS', 53, 640, 205, red, 'Display')
writeFileSync('../site/ranked.jpg', canvas.toBuffer('image/jpeg', 94))

// Leave gaps for the names that travel from the SQL to the generated fields.
const query = sql.replaceAll('      ', '    ').replaceAll('\n    ) AS', ') AS')
  .replace('FROM books\n)', 'FROM books)').split('\n')
const structs = generated.match(/pub struct RankedBooks\w+ \{[^}]+\}/g).reverse().join('\n').split('\n')
const fields = []
const scaffold = structs.map((line, i) => {
  const name = line.match(/pub (\w+):/)?.[1]
  if (!name) return line
  const param = query.some(s => s.includes('@' + name))
  const row = query.findIndex(s => param ? s.includes('@' + name) : s.startsWith('SELECT ') && s.includes('.' + name))
  const column = query[row].indexOf((param ? '@' : '.') + name) + 1
  // Plex is monospaced: 50 px type has a 30 px advance.
  fields.push({ name, x: 37 + column * 30, y: 55 + row * 50, endY: 55 + i * 50 })
  query[row] = query[row].slice(0, column) + ' '.repeat(name.length) + query[row].slice(column + name.length)
  return line.replace(name, ' '.repeat(name.length))
})

const fps = 24
const encoder = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps),
  '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-movflags', '+faststart',
  '../site/ranked.mp4'], { stdio: ['pipe', 'inherit', 'inherit'] })
const finished = once(encoder, 'close')
async function hold(frames) {
  const png = canvas.toBuffer('image/png')
  for (let i = 0; i < frames; i++) {
    if (!encoder.stdin.write(png)) await once(encoder.stdin, 'drain')
  }
}
function ease(t) {
  const x = Math.max(0, Math.min(1, t))
  return x * x * (3 - 2 * x)
}
const mark = readFileSync('../site/mark.svg', 'utf8').match(/<path d="([^"]+)"/)[1]
const layers = mark.split(/(?=M)/).map(path => new Path2D(path))
const drop = new Path2D('M0 -54 C-6 -30 -31 -13 -31 9 A31 31 0 0 0 31 9 C31 -13 6 -30 0 -54Z')
async function logo(seconds, closing) {
  for (let f = 0; f < seconds * fps; f++) {
    clear()
    const t = f / fps
    layers.forEach((layer, i) => {
      const p = ease((t - (2 - i) * 0.12) / 0.45)
      g.save()
      g.globalAlpha = p
      g.translate(512, (closing ? 112 : 175) - 100 * (1 - p))
      g.scale(8, 8)
      g.fillStyle = '#ff3042'
      g.fill(layer)
      g.restore()
    })
    g.globalAlpha = ease((t - 0.25) / 0.55)
    g.font = '172px Display'
    const left = (1280 - g.measureText('BLOODQLC').width) / 2
    const baseline = closing ? 585 : 648
    text('BLOOD', left, baseline, 172, paper, 'Display')
    text('QLC', left + g.measureText('BLOOD').width, baseline, 172, red, 'Display')
    if (closing) {
      g.globalAlpha = ease((t - 0.6) / 0.4)
      text('Write SQL. Get typed Blood.', 235, 700, 50)
      for (const [x, y, size, delay] of [[132, 466, 1.2, 0.4], [320, 223, 0.75, 0.9],
        [909, 306, 1, 0.55], [1115, 151, 0.6, 1.1], [1150, 574, 1.35, 0.75]]) {
        const p = ease((t - delay) / 1.2)
        g.save()
        g.globalAlpha = p
        g.translate(x, y - 175 * (1 - p))
        g.scale(size, size)
        g.fillStyle = red
        g.fill(drop)
        g.restore()
      }
    }
    await hold(1)
  }
}
await logo(1.5, false)
const transition = 2.5 * fps
for (let f = 0; f <= transition; f++) {
  const t = f / transition
  clear()
  g.globalAlpha = 1 - ease(t / 0.2)
  query.forEach((line, i) => text(line, 37, 55 + i * 50, 50))
  g.globalAlpha = 1
  fields.forEach(({ name, x, y, endY }, i) => {
    const p = ease((t - 0.2 - i * 0.055) / 0.325)
    text(name, x + (277 - x) * p, y + (endY - y) * p, 50, red)
  })
  g.globalAlpha = ease((t - 0.8) / 0.2)
  scaffold.forEach((line, i) => text(line, 37, 55 + i * 50, 50))
  call.forEach((line, i) => text(line, 37, 590 + i * 50, 49, i === 1 ? red : paper))
  await hold(f === 0 ? 5 * fps : f === transition ? 6 * fps + 1 : 1)
}
await logo(3, true)
encoder.stdin.end()
if ((await finished)[0] !== 0) throw Error('FFmpeg failed to render RankedBooks')
