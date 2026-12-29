const fixButton = document.querySelector('#fix')
const join = document.querySelector('#join-example')
const issues = document.querySelector('#issues')
const issueButtons = issues.querySelectorAll('button')
const request = document.querySelector('.diagnostic p')
const migration = document.querySelector('#migration')
function showFix(fixed) {
  join.classList.toggle('fixed', fixed)
  fixButton.textContent = fixed ? 'Show error ←' : 'Show agent’s fix →'
}
fixButton.onclick = () => showFix(!join.classList.contains('fixed'))
issueButtons.forEach((button) => {
  button.onclick = () => {
    issueButtons.forEach((item) => item.setAttribute('aria-pressed', item === button))
    migration.hidden = button === issueButtons[0]
    request.hidden = !migration.hidden
    const { column, fix } = button.dataset
    join.querySelector('u').textContent = 'b.' + column
    join.querySelector('.outcome span').textContent = 'b.' + column
    join.querySelector('ins').textContent = 'b.' + fix
    showFix(false)
  }
})
issues.hidden = false
fixButton.hidden = false

const examples = [
  ['GetAuthor :one', 'WHERE id = ?;', 'let author = queries.get_author(1)?', 'author: Author'],
  [
    'ListAuthors :many',
    'ORDER BY name;',
    'let authors = queries.list_authors()?',
    'authors: Vec<Author>',
  ],
  ['DeleteAuthor :exec', 'WHERE id = ?;', 'queries.delete_author(1)?', 'No rows returned'],
]
const buttons = document.querySelectorAll('.choices button')
buttons.forEach((button, index) => {
  button.onclick = () => {
    buttons.forEach((item) => item.setAttribute('aria-pressed', item === button))
    const [name, clause, call, result] = examples[index]
    const sql = index === 2 ? '<b>DELETE</b>' : '<b>SELECT</b> *'
    const query = document.querySelector('#query')
    query.innerHTML = `<i>-- name: ${name}</i>
${sql} <b>FROM</b> authors
${clause.replace(/^(WHERE|ORDER BY)/, '<b>$1</b>')}`
    const output = document.querySelector('#call')
    output.innerHTML = call.replace(/^let/, '<b>let</b>') + '\n<i></i>'
    output.querySelector('i').textContent = '// ' + result
  }
})
const film = document.querySelector('dialog')
const video = film.querySelector('video')
document.querySelector('#watch').onclick = (event) => {
  event.preventDefault()
  film.showModal()
  video.play().catch(() => {})
}
document.querySelector('#close').onclick = () => film.close()
film.onclose = () => video.pause()
document.querySelectorAll('[data-copy]').forEach((button) => {
  const source = document.getElementById(button.dataset.copy)
  button.hidden = false
  button.onclick = async () => {
    try {
      await navigator.clipboard.writeText(source.textContent)
      button.textContent = 'Copied'
    } catch {
      window.getSelection().selectAllChildren(source)
      button.textContent = 'Selected'
    }
    setTimeout(() => (button.textContent = 'Copy'), 2000)
  }
})
const filters = document.querySelector('#benchmarks .filters')
const engines = filters.querySelectorAll('button')
const overviews = document.querySelectorAll('#benchmarks .shared')
function engineTable(overview, index) {
  if (!index) return overview
  const table = overview.cloneNode(true)
  table.classList.remove('shared')
  table.setAttribute('aria-label', engines[index].textContent + ' · ' + overview.getAttribute('aria-label'))
  const labels = ['Before', 'After', 'Speedup']
  labels.forEach((label, i) => (table.rows[0].cells[i + 1].textContent = label))
  for (const row of table.tBodies[0].rows) {
    const source = row.cells[index]
    const { before, after } = source.dataset
    const values = [before, after, source.firstChild.textContent]
    const max = Math.max(parseFloat(before), parseFloat(after))
    values.forEach((value, i) => {
      const cell = row.cells[i + 1]
      cell.dataset.label = labels[i]
      cell.textContent = value
      if (i < 2) cell.style.setProperty('--relative', parseFloat(value) / max)
    })
  }
  return table
}
engines.forEach((button, index) => {
  button.onclick = () => {
    engines.forEach((item) => item.setAttribute('aria-pressed', item === button))
    document.querySelectorAll('#benchmarks table').forEach((table, i) => {
      table.replaceWith(engineTable(overviews[i], index))
    })
  }
})
filters.hidden = false

const storage = document.querySelector('#crypt .filters')
const more = document.querySelector('#crypt-more')
const mailRows = document.querySelectorAll('#crypt-results tbody tr')
function updateCrypt() {
  const active = storage.querySelector('[aria-pressed="true"]').dataset.storage
  const expanded = more.getAttribute('aria-expanded') === 'true'
  mailRows.forEach((row) => {
    row.hidden = row.dataset.storage !== active || (!expanded && row.hasAttribute('data-extra'))
  })
  more.textContent = expanded ? 'Show four highlights ↑' : 'Show all 12 workloads ↓'
}
const modes = storage.querySelectorAll('button')
modes.forEach((button) => {
  button.onclick = () => {
    modes.forEach((item) => item.setAttribute('aria-pressed', item === button))
    updateCrypt()
  }
})
more.onclick = () => {
  more.setAttribute('aria-expanded', more.getAttribute('aria-expanded') !== 'true')
  updateCrypt()
}
updateCrypt()
storage.hidden = false
more.hidden = false
