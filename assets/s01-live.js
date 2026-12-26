/* May this key borrow this role? Same account, one user, one role. run() is pure, so node can test it. */
(function (root) {
  var GROUPS = [
    ["policy", "The key's policy", [["nothing", "Says nothing"], ["allow", "Allows letters-*"], ["deny", "Denies it"]]],
    ["trust", "The role trusts", [["other", "Another user"], ["account", "The whole account"], ["name", "This user by name"]]],
    ["limit", "Limit on the key", [["none", "No boundary"], ["files", "Boundary: only files"]]]
  ];
  function run(c) {
    var limited = c.limit === "files", role = c.trust !== "other";
    // Named in the trust rule: the user needs no Allow of its own, and a missing Allow in the boundary does not stop it.
    var key = c.policy === "deny" ? false : c.trust === "name" ? true : c.policy === "allow" && !limited;
    var say = c.policy === "deny" ? "A Deny wins, whatever the role says. This is the safest way to close a door quickly."
      : !role ? "The role trusts somebody else. So the door stays closed, whatever the key's policy says. A door needs both sides."
      : c.trust === "name" ? (limited ? "Surprise: the door is open. The role names this user, and then a boundary on the user does not stop it. Only a Deny does."
        : c.policy === "nothing" ? "The key's policy says nothing about it, and the door is still open. If you read only the policy of the key, you miss this one." : "Open, and you have to close it twice: removing the Allow from the key's policy is not enough.")
      : c.policy === "nothing" ? "The whole account is trusted, but that only means: each user needs its own Allow. This one has none."
      : limited ? "The policy allows it, but the boundary does not. Both have to say yes." : "Both sides say yes. The star in letters-* also opens every role that somebody creates later with this kind of name.";
    return { key: key, role: role, open: key && role, say: say };
  }
  if (typeof module !== "undefined") module.exports = { run: run, GROUPS: GROUPS };
  if (typeof document === "undefined") return;
  var box = document.getElementById("borrow-lab");
  if (!box) return;
  var c = { policy: "allow", trust: "account", limit: "none" };
  box.innerHTML = GROUPS.map(function (g) {
    return '<div class="lp-row" role="group" aria-label="' + g[1] + '"><b class="lp-name">' + g[1] + "</b>" + g[2].map(function (o) { return '<button type="button" class="lp-btn" data-g="' + g[0] + '" data-v="' + o[0] + '">' + o[1] + "</button>"; }).join("") + "</div>";
  }).join("") + '<div class="two"></div><p class="lp-say" aria-live="polite"></p>';
  function cell(kind, title, text) { return '<div class="two-box ' + kind + '"><b>' + title + "</b><span>" + text + "</span></div>"; }
  function draw() {
    var o = run(c);
    box.querySelectorAll("[data-g]").forEach(function (b) { var on = c[b.getAttribute("data-g")] === b.getAttribute("data-v"); b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); });
    box.querySelector(".two").innerHTML = [cell("", "The key", "nightly-print"), cell(o.key ? "yes" : "no", "Key side: " + (o.key ? "yes" : "no"), c.trust === "name" && o.key ? "needs no Allow of its own" : "policy and boundary"), cell(o.role ? "yes" : "no", "Role side: " + (o.role ? "yes" : "no"), "the trust rule"), cell(o.open ? "yes" : "no", o.open ? "Borrowed" : "Refused", "the role letters-reader")].join("<i>&rarr;</i>");
    box.querySelector(".lp-say").textContent = o.say;
  }
  box.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; c[b.getAttribute("data-g")] = b.getAttribute("data-v"); draw(); });
  draw();
})(typeof window !== "undefined" ? window : globalThis);
