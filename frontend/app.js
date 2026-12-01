// The frontend talks to the backend using fetch() and the REST API.
const API = "/api/tasks";   // same server serves both pages and API

const list = document.getElementById("task-list");
const form = document.getElementById("task-form");
const statusEl = document.getElementById("status");

function setStatus(message, isError = false) {
  statusEl.textContent = message;
  statusEl.className = "status" + (isError ? " error" : "");
}

// Small helper that calls the API and throws a readable error if it fails
async function request(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(body.error || "Request failed");
  return body;
}

// READ
async function loadTasks() {
  try {
    const tasks = await request(API);
    render(tasks);
    setStatus(tasks.length ? "" : "");
  } catch (err) {
    setStatus("Could not load tasks. Is the server running?", true);
  }
}

function render(tasks) {
  list.innerHTML = "";
  if (tasks.length === 0) {
    const empty = document.createElement("li");
    empty.className = "empty";
    empty.textContent = "No tasks yet. Add your first one above.";
    list.appendChild(empty);
    return;
  }
  tasks.forEach((task) => list.appendChild(taskItem(task)));
}

function taskItem(task) {
  const li = document.createElement("li");
  if (task.done) li.className = "done";

  const check = document.createElement("input");
  check.type = "checkbox";
  check.checked = task.done;
  check.setAttribute("aria-label", "Mark done");
  check.addEventListener("change", () => update(task.id, { done: check.checked }));

  const text = document.createElement("div");
  const title = document.createElement("div");
  title.className = "title";
  title.textContent = task.title;           // textContent keeps it safe from XSS
  const desc = document.createElement("div");
  desc.className = "desc";
  desc.textContent = task.description;
  text.append(title, desc);

  const actions = document.createElement("div");
  actions.className = "actions";
  const edit = document.createElement("button");
  edit.className = "ghost";
  edit.textContent = "Edit";
  edit.addEventListener("click", () => {
    const newTitle = prompt("Edit title:", task.title);
    if (newTitle === null) return;
    const newDesc = prompt("Edit details:", task.description);
    if (newDesc === null) return;
    update(task.id, { title: newTitle, description: newDesc });
  });
  const del = document.createElement("button");
  del.className = "ghost delete";
  del.textContent = "Delete";
  del.addEventListener("click", () => remove(task.id));
  actions.append(edit, del);

  li.append(check, text, actions);
  return li;
}

// CREATE
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const title = document.getElementById("title").value;
  const description = document.getElementById("description").value;
  try {
    await request(API, { method: "POST", body: JSON.stringify({ title, description }) });
    form.reset();
    setStatus("Task added.");
    loadTasks();
  } catch (err) {
    setStatus(err.message, true);
  }
});

// UPDATE
async function update(id, changes) {
  try {
    await request(`${API}/${id}`, { method: "PUT", body: JSON.stringify(changes) });
    setStatus("Task updated.");
    loadTasks();
  } catch (err) {
    setStatus(err.message, true);
  }
}

// DELETE
async function remove(id) {
  if (!confirm("Delete this task?")) return;
  try {
    await request(`${API}/${id}`, { method: "DELETE" });
    setStatus("Task deleted.");
    loadTasks();
  } catch (err) {
    setStatus(err.message, true);
  }
}

loadTasks();
