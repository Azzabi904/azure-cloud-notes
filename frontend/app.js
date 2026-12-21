const API = "http://127.0.0.1:8000";
const list = document.getElementById("list");

async function load() {
  const res = await fetch(`${API}/tasks`);
  const tasks = await res.json();
  list.innerHTML = "";
  for (const t of tasks) {
    const li = document.createElement("li");
    li.innerHTML = `
      <input type="checkbox" ${t.completed ? "checked" : ""}>
      <span class="${t.completed ? "done" : ""}"></span>
      <button>🗑</button>`;
    li.querySelector("span").textContent = t.title;
    li.querySelector("input").onchange = (e) =>
      update(t.id, t.title, e.target.checked);
    li.querySelector("button").onclick = () => remove(t.id);
    list.appendChild(li);
  }
}

async function update(id, title, completed) {
  await fetch(`${API}/tasks/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title, completed }),
  });
  load();
}

async function remove(id) {
  await fetch(`${API}/tasks/${id}`, { method: "DELETE" });
  load();
}

document.getElementById("form").onsubmit = async (e) => {
  e.preventDefault();
  const input = document.getElementById("title");
  await fetch(`${API}/tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title: input.value }),
  });
  input.value = "";
  load();
};

load();