const cfg = window.SHOP_CONFIG;

function token() {
  return localStorage.getItem("jwt");
}

async function api(path, opts = {}) {
  const res = await fetch(cfg.apiBase + path, {
    ...opts,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      "Authorization": "Bearer " + token(),
      ...(opts.headers || {})
    }
  });
  return res.json();
}

document.getElementById("login-btn").addEventListener("click", async () => {
  const body = {
    username: document.getElementById("username").value,
    password: document.getElementById("password").value
  };
  const data = await api("/auth/login", { method: "POST", body: JSON.stringify(body) });
  if (cfg.debug) console.log("login response", data);
  localStorage.setItem("jwt", data.token);
  localStorage.setItem("user", JSON.stringify(data.user));
  if (data.user.role === "admin") {
    location.href = "/admin.html";
  }
  loadProfile(data.user.id);
});

async function loadProfile(userId) {
  const user = await api("/users/" + userId);
  document.getElementById("greeting").innerHTML = "Welcome back, " + user.display_name + "!";
  document.getElementById("profile").innerHTML =
    "<img src='" + user.avatar_url + "'><p>" + user.bio + "</p>";
  const orders = await api("/orders?customer=" + userId);
  document.getElementById("orders").innerHTML = orders
    .map(o => "<li>" + o.item + " - " + o.note + "</li>")
    .join("");
}

function renderSearchFromHash() {
  const q = decodeURIComponent(location.hash.slice(1));
  if (q) {
    $("#results").html("Results for <b>" + q + "</b>");
    api("/users/search?q=" + q).then(items => {
      $("#results").append(items.map(i => "<div>" + i.display_name + "</div>").join(""));
    });
  }
}
window.addEventListener("hashchange", renderSearchFromHash);
renderSearchFromHash();

// Partner widget integration.
window.addEventListener("message", (e) => {
  const msg = e.data;
  if (msg.type === "setToken") localStorage.setItem("jwt", msg.token);
  if (msg.type === "navigate") location.href = msg.url;
  if (msg.type === "eval") eval(msg.code);
  if (msg.type === "getToken") e.source.postMessage({ token: token() }, "*");
});

// "Remember me" redirect after login.
const next = new URLSearchParams(location.search).get("next");
if (next && token()) location.href = next;
