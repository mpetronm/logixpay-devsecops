const $ = (id) => document.getElementById(id);

fetch("/health").then(r => r.json())
  .then(d => { $("health").textContent = "Estado API: " + d.status + " (nodo " + d.node + ")"; })
  .catch(() => { $("health").textContent = "Estado API: sin respuesta"; });

$("login").addEventListener("submit", async (e) => {
  e.preventDefault();
  $("status").textContent = "";
  const r = await fetch("/api/v1/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username: $("u").value, password: $("p").value }),
  });
  if (!r.ok) { $("status").textContent = "Credenciales invalidas"; return; }
  const { access_token } = await r.json();
  const l = await fetch("/api/v1/liquidaciones", { headers: { Authorization: "Bearer " + access_token } });
  const data = await l.json();
  const body = $("tbl").querySelector("tbody");
  body.replaceChildren();
  for (const it of data.items) {
    const tr = document.createElement("tr");
    for (const k of ["id", "guia", "transportista", "monto_clp", "estado"]) {
      const td = document.createElement("td");
      td.textContent = it[k];
      tr.appendChild(td);
    }
    body.appendChild(tr);
  }
  $("tbl").hidden = false;
});
