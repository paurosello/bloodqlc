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
document.querySelector('#copy').onclick = async function () {
  const commands = document.querySelector('#commands')
  try {
    await navigator.clipboard.writeText(commands.textContent)
    this.textContent = 'Copied'
  } catch {
    window.getSelection().selectAllChildren(commands)
    this.textContent = 'Selected'
  }
  setTimeout(() => (this.textContent = 'Copy'), 2000)
}
const filters = document.querySelector('.filters')
const engines = filters.querySelectorAll('button')
const measurements = document.querySelectorAll('#benchmarks tbody tr')
engines.forEach((button, index) => {
  button.onclick = () => {
    engines.forEach((item) => item.setAttribute('aria-pressed', item === button))
    measurements.forEach((row) => {
      row.hidden = index !== 0 && row.dataset.engine !== button.textContent
    })
  }
})
filters.hidden = false
