const styleButtons = Array.from(document.querySelectorAll("[data-set-style]"));
const viewButtons = Array.from(document.querySelectorAll("[data-set-view]"));
const views = document.querySelectorAll("[data-view]");
const iceTitles = { broadcast: "Rinkside", whiteboard: "Tactics board", album: "On the ice" };

function setPressed(buttons, predicate) {
  for (const button of buttons) {
    button.setAttribute("aria-pressed", String(predicate(button)));
  }
}

function showRoute() {
  const [requestedStyle, requestedView] = window.location.hash.slice(1).split("/");
  const style = styleButtons.some(button => button.dataset.setStyle === requestedStyle) ? requestedStyle : "broadcast";
  const view = viewButtons.some(button => button.dataset.setView === requestedView) ? requestedView : "match";

  document.body.dataset.style = style;
  document.body.dataset.screen = view;
  document.querySelector("#ice-heading").textContent = iceTitles[style];
  setPressed(styleButtons, button => button.dataset.setStyle === style);
  setPressed(viewButtons, button => button.dataset.setView === view);
  for (const panel of views) {
    panel.hidden = panel.dataset.view !== view;
  }
  document.querySelector(".standalone-meta").hidden = view !== "shootout";
  const run = document.querySelector(".run-meta");
  const wins = view === "draft" ? 3 : 2;
  document.querySelector("#run-wins").textContent = wins;
  run.setAttribute("aria-label", "Winter Cup, game 4, run record " + wins + " wins and 1 loss");
  run.hidden = view === "shootout";
}

function openScreen(style, view) {
  window.history.replaceState(null, "", "#" + style + "/" + view);
  showRoute();
}

for (const button of styleButtons) {
  button.addEventListener("click", () => openScreen(button.dataset.setStyle, document.body.dataset.screen));
}
for (const button of viewButtons) {
  button.addEventListener("click", () => openScreen(document.body.dataset.style, button.dataset.setView));
}
window.addEventListener("hashchange", showRoute);
showRoute();

const tactics = Array.from(document.querySelectorAll("[data-tactic]"));
const setTactic = document.querySelector("#set-tactic");
let activeTactic = "balanced";
let chosenTactic = "defend";

function tacticName(id) {
  return tactics.find(button => button.dataset.tactic === id).querySelector("strong").textContent;
}

function showTactics() {
  setPressed(tactics, button => button.dataset.tactic === chosenTactic);
  for (const button of tactics) {
    const status = button.querySelector(".tactic-state");
    const active = button.dataset.tactic === activeTactic;
    const selected = button.dataset.tactic === chosenTactic;
    button.dataset.active = String(active);
    status.hidden = !active && !selected;
    status.textContent = active ? "In use" : "Selected";
  }
  setTactic.disabled = chosenTactic === activeTactic;
  const name = tacticName(chosenTactic);
  document.querySelector("#tactic-action-label").textContent = setTactic.disabled ? name + " is in use" : "Set " + name;
  setTactic.lastElementChild.hidden = setTactic.disabled;
}

for (const button of tactics) {
  button.addEventListener("click", () => {
    chosenTactic = button.dataset.tactic;
    showTactics();
  });
}

setTactic.addEventListener("click", () => {
  activeTactic = chosenTactic;
  document.querySelector("#danger-us").textContent = "0";
  document.querySelector("#danger-them").textContent = "0";
  document.querySelector(".bench-brief p").textContent = "Chance counts reset when you change your tactic.";
  document.querySelector("#bench-status").textContent = tacticName(activeTactic) + " set. Match remains paused.";
  showTactics();
});

const speedButtons = Array.from(document.querySelectorAll("[data-speed]"));
for (const button of speedButtons) {
  button.addEventListener("click", () => setPressed(speedButtons, item => item === button));
}
showTactics();

const rewards = Array.from(document.querySelectorAll("[data-reward]"));
const lockDraft = document.querySelector("#lock-draft");
let chosenReward = rewards.find(button => button.getAttribute("aria-pressed") === "true");

for (const button of rewards) {
  button.addEventListener("click", () => {
    chosenReward = button;
    setPressed(rewards, item => item === chosenReward);
    for (const item of rewards) {
      item.querySelector(".reward-state").textContent = item === chosenReward ? "Selected" : "Choose";
    }
    lockDraft.firstElementChild.textContent = "Draft " + chosenReward.querySelector(".card-info strong").textContent;
  });
}

lockDraft.addEventListener("click", () => {
  const name = chosenReward.querySelector(".card-info strong").textContent;
  document.querySelector("#draft-status").textContent = name + " equipped for the next match.";
  lockDraft.firstElementChild.textContent = "Reward drafted";
  lockDraft.lastElementChild.hidden = true;
  lockDraft.disabled = true;
  for (const button of rewards) {
    button.querySelector(".reward-state").textContent = button === chosenReward ? "Drafted" : "Passed";
    button.disabled = true;
  }
});

const shootoutChoices = Array.from(document.querySelectorAll("[data-shootout]"));
for (const button of shootoutChoices) {
  button.addEventListener("click", () => {
    setPressed(shootoutChoices, item => item === button);
    document.querySelector("#shootout-status").textContent = button.dataset.shootout === "coach"
      ? "Coached attempt selected."
      : "Manual attempt selected.";
  });
}

