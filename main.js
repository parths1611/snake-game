import {
  BOARD_SIZE,
  createInitialState,
  nextDirection,
  step,
  cellKey,
} from "./snake-logic.js";

const TICK_MS = 140;

const boardEl = document.querySelector("#board");
const scoreEl = document.querySelector("#score");
const statusEl = document.querySelector("#status");
const restartEl = document.querySelector("#restart");
const pauseEl = document.querySelector("#pause");
const controlEls = document.querySelectorAll("[data-dir]");

let state = createInitialState();
let pendingDirection = state.direction;
let timerId = null;
let isPaused = false;
const cells = [];

function buildBoard() {
  const frag = document.createDocumentFragment();
  for (let i = 0; i < BOARD_SIZE * BOARD_SIZE; i += 1) {
    const cell = document.createElement("div");
    cell.className = "cell";
    cells.push(cell);
    frag.appendChild(cell);
  }
  boardEl.appendChild(frag);
}

function indexFromPos(pos) {
  return pos.y * BOARD_SIZE + pos.x;
}

function setStatus() {
  if (state.isGameOver) {
    statusEl.textContent = "Game Over";
    return;
  }
  statusEl.textContent = isPaused ? "Paused" : "Running";
}

function render() {
  cells.forEach((cell) => {
    cell.classList.remove("snake", "food");
  });

  state.snake.forEach((segment) => {
    const index = indexFromPos(segment);
    const cell = cells[index];
    if (cell) {
      cell.classList.add("snake");
    }
  });

  if (state.food) {
    const foodCell = cells[indexFromPos(state.food)];
    if (foodCell) {
      foodCell.classList.add("food");
    }
  }

  scoreEl.textContent = String(state.score);
  setStatus();
}

function normalizeKey(key) {
  switch (key) {
    case "ArrowUp":
    case "w":
    case "W":
      return "up";
    case "ArrowDown":
    case "s":
    case "S":
      return "down";
    case "ArrowLeft":
    case "a":
    case "A":
      return "left";
    case "ArrowRight":
    case "d":
    case "D":
      return "right";
    default:
      return null;
  }
}

function applyDirection(requested) {
  pendingDirection = nextDirection(state.direction, requested);
}

function gameTick() {
  if (isPaused) {
    return;
  }
  state = {
    ...state,
    direction: pendingDirection,
  };
  state = step(state);
  render();

  if (state.isGameOver) {
    clearInterval(timerId);
    timerId = null;
  }
}

function startLoop() {
  if (timerId !== null) {
    clearInterval(timerId);
  }
  timerId = setInterval(gameTick, TICK_MS);
}

function restart() {
  state = createInitialState();
  pendingDirection = state.direction;
  isPaused = false;
  pauseEl.textContent = "Pause";
  render();
  startLoop();
}

function togglePause() {
  if (state.isGameOver) {
    return;
  }
  isPaused = !isPaused;
  pauseEl.textContent = isPaused ? "Resume" : "Pause";
  setStatus();
}

document.addEventListener("keydown", (event) => {
  if (event.key === " ") {
    event.preventDefault();
    togglePause();
    return;
  }

  const requested = normalizeKey(event.key);
  if (!requested) {
    return;
  }
  event.preventDefault();
  applyDirection(requested);
});

controlEls.forEach((button) => {
  button.addEventListener("click", () => {
    const requested = button.getAttribute("data-dir");
    applyDirection(requested);
  });
});

restartEl.addEventListener("click", restart);
pauseEl.addEventListener("click", togglePause);

buildBoard();
render();
startLoop();

// Useful in browser console for quick sanity checks.
window.__snakeDebug = {
  getState: () => ({ ...state, snake: state.snake.map((p) => ({ ...p })) }),
  occupied: () => new Set(state.snake.map(cellKey)),
  restart,
  togglePause,
};
