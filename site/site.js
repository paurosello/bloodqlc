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

const buttons = document.querySelectorAll('.choices button')
buttons.forEach((button) => {
  button.onclick = () => {
    buttons.forEach((item) => {
      item.setAttribute('aria-pressed', item === button)
      document.getElementById(item.getAttribute('aria-controls')).hidden = item !== button
    })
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
engines.forEach((button, index) => {
  button.onclick = () => {
    engines.forEach((item) => item.setAttribute('aria-pressed', item === button))
    document.querySelectorAll('#benchmarks .shared tr').forEach((row) => {
      for (const cell of row.cells) {
        cell.hidden = index !== 0 && cell.cellIndex !== 0 && cell.cellIndex !== index
      }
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
