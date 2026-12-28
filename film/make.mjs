import { createCanvas, GlobalFonts } from '@napi-rs/canvas'
import { writeFileSync, mkdirSync } from 'node:fs'
import { resolve } from 'node:path'
import { execFileSync } from 'node:child_process'
mkdirSync('build', { recursive: true })
GlobalFonts.registerFromPath('../site/fonts/anton.ttf', 'Display')
GlobalFonts.registerFromPath('../site/fonts/plex.ttf', 'Code')
const red = '#ff3042',
  paper = '#f3efe9'
let seed = 10
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647
// Project each cylindrical slice onto a noisy halftone screen.
function slice(i) {
  const c = createCanvas(1000, 1000),
    g = c.getContext('2d')
  g.translate(500, 500)
  g.rotate(-0.255)
  g.translate(0, (i - 1) * 222)
  g.fillStyle = '#0a0909'
  g.beginPath()
  g.ellipse(0, -65, 383, 128, 0, Math.PI, 2 * Math.PI)
  g.ellipse(0, 65, 383, 128, 0, 0, Math.PI)
  g.fill()
  for (let y = -245; y < 265; y += 4) {
    for (let x = -480 + (y % 8); x < 480; x += 4) {
      const u = x / 383,
        v = (y + 65) / 128,
        edge = Math.sqrt(Math.max(0, 1 - u * u))
      const face = Math.hypot(u, v)
      const depth = y + 65 - edge * 128
      const side = Math.abs(u) < 1 && depth > 0 && depth < 130
      let light = 0
      if (face <= 1) light = 0.62 - 0.21 * u - 0.14 * v + 0.08 * Math.sin(face * 105)
      if (side)
        light = 0.07 + 0.46 * Math.pow(Math.sin(3.2 * u - 0.12), 4) - 0.12 * u - (0.1 * depth) / 130
      if (Math.abs(face - 1) < 0.021 || (side && depth > 125)) light = 1
      if (!light) continue
      const dust = rnd() ** 16
      const r = Math.max(0.4, light * 3.1 + rnd() * 0.85 - 0.4)
      g.fillStyle = rnd() < 0.11 ? '#bc091f' : red
      g.fillRect(
        x + (rnd() - 0.5) * (1 + dust * 145) - r,
        y + (rnd() - 0.5) * (1 + dust * 140) - r,
        2 * r,
        2 * r,
      )
    }
  }
  return c
}
const stack = createCanvas(1000, 1000),
  layers = [slice(0), slice(1), slice(2)]
for (const c of [...layers].reverse()) stack.getContext('2d').drawImage(c, 0, 0)
writeFileSync('../site/stack.png', stack.toBuffer('image/png'))
const project = { version: 1, rate: '30/1', size: [1600, 900], media: {}, clips: [] }
const tween = (a, b, end = 14) => [
  { at: 0, value: a, ease: 'smooth' },
  { at: end, value: b },
]
function clip(id, at, end, draw, transform = {}) {
  const canvas = createCanvas(1600, 900),
    g = canvas.getContext('2d')
  draw(g)
  writeFileSync('build/' + id + '.png', canvas.toBuffer('image/png'))
  project.media[id] = id + '.png'
  project.clips.push({
    id,
    at,
    duration: end - at,
    track: project.clips.length,
    src: id,
    in: 0,
    transform,
  })
}
function line(id, at, end, value, x, y, size, color = paper, font = 'Display') {
  clip(
    id,
    at,
    end,
    (g) => {
      g.font = size + 'px ' + font
      g.fillStyle = color
      g.fillText(value, x, y)
      if (g.measureText(value).width + x > 1590) throw Error(value)
    },
    { ty: tween(65, 0), opacity: tween(0, 1, 9) },
  )
}
clip('black', 0, 480, (g) => {
  g.fillStyle = '#0a0909'
  g.fillRect(0, 0, 1600, 900)
})
function disks(start, end) {
  for (let i = 2; i >= 0; i--) {
    clip(
      'disk' + start + i,
      start + (2 - i) * 4,
      end,
      (g) => g.drawImage(layers[i], 716, 10, 880, 880),
      {
        ty: tween((i - 1) * 430 + 60, 0, 27),
        tx: tween(520, 0, 24),
        rotation: tween(-18, 0, 30),
        anchor_x: 1156,
        anchor_y: 450,
      },
    )
  }
}
disks(0, 87)
line('write', 6, 87, 'WRITE', 100, 403, 220)
line('sql', 13, 87, 'SQL.', 100, 655, 250, red)
line('first', 87, 207, '01   /   query.sql', 110, 175, 40, red, 'Code')
line('query', 90, 207, '-- name: GetAuthor :one', 110, 390, 64, paper, 'Code')
line('select', 104, 207, 'SELECT * FROM authors', 110, 489, 76, paper, 'Code')
line('where', 114, 207, 'WHERE id = ?;', 110, 588, 76, red, 'Code')
line('command', 175, 231, '$ bloodqlc generate', 110, 775, 49, red, 'Code')
line('second', 213, 383, '02   /   Blood', 110, 175, 40, red, 'Code')
line('call', 226, 383, 'let author = queries.get_author(1)?', 110, 340, 62, paper, 'Code')
line('model', 249, 383, 'Author {', 110, 478, 54, red, 'Code')
for (const [i, t] of ['  id: i64', '  name: str', '  bio: Option<str>', '}'].entries())
  line('field' + i, 258 + i * 6, 383, t, 110, 550 + i * 72, 54, i === 3 ? red : paper, 'Code')
disks(383, 480)
line('title', 389, 480, 'BLOODQLC', 83, 472, 174)
line('tag', 398, 480, 'Typed SQL for Blood.', 90, 562, 48, red, 'Code')
line('url', 405, 480, 'github.com/paurosello/bloodqlc', 90, 782, 32, paper, 'Code')
writeFileSync('build/film.json', JSON.stringify(project, null, 2))
const banner = createCanvas(1600, 500),
  g = banner.getContext('2d')
g.fillStyle = '#0b0a0a'
g.fillRect(0, 0, 1600, 500)
g.drawImage(stack, 984, -32, 564, 564)
g.font = '210px Display'
g.fillStyle = paper
g.fillText('BLOOD', 85, 300)
g.fillStyle = red
g.fillText('QLC', 85 + g.measureText('BLOOD').width, 300)
g.font = '40px Code'
g.fillStyle = paper
g.fillText('Write SQL. Get typed Blood.', 90, 395)
writeFileSync('../site/banner.jpg', banner.toBuffer('image/jpeg', 90))

if (!process.argv.includes('--art-only')) {
  const cwd = process.env.BLOODSHOT_ROOT
  if (!cwd) throw Error('Set BLOODSHOT_ROOT to a configured Bloodshot checkout')
  execFileSync(
    'bloodshot',
    ['project', 'render', resolve('build/film.json'), '-o', resolve('../site/bloodqlc.mp4')],
    { cwd, stdio: 'inherit' },
  )
}
