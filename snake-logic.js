export const BOARD_SIZE = 20;
export const INITIAL_DIRECTION = "right";

const DIRECTION_VECTORS = {
  up: { x: 0, y: -1 },
  down: { x: 0, y: 1 },
  left: { x: -1, y: 0 },
  right: { x: 1, y: 0 },
};

const OPPOSITES = {
  up: "down",
  down: "up",
  left: "right",
  right: "left",
};

export function cellKey(pos) {
  return `${pos.x},${pos.y}`;
}

export function isInsideBoard(pos, boardSize = BOARD_SIZE) {
  return pos.x >= 0 && pos.x < boardSize && pos.y >= 0 && pos.y < boardSize;
}

export function createInitialSnake(boardSize = BOARD_SIZE) {
  const mid = Math.floor(boardSize / 2);
  return [
    { x: mid, y: mid },
    { x: mid - 1, y: mid },
    { x: mid - 2, y: mid },
  ];
}

export function nextDirection(currentDirection, requestedDirection) {
  if (!requestedDirection) {
    return currentDirection;
  }
  if (OPPOSITES[currentDirection] === requestedDirection) {
    return currentDirection;
  }
  return requestedDirection;
}

export function placeFood(snake, boardSize = BOARD_SIZE, random = Math.random) {
  const occupied = new Set(snake.map(cellKey));
  const free = [];

  for (let y = 0; y < boardSize; y += 1) {
    for (let x = 0; x < boardSize; x += 1) {
      const key = `${x},${y}`;
      if (!occupied.has(key)) {
        free.push({ x, y });
      }
    }
  }

  if (free.length === 0) {
    return null;
  }

  const index = Math.floor(random() * free.length);
  return free[index];
}

export function createInitialState(boardSize = BOARD_SIZE, random = Math.random) {
  const snake = createInitialSnake(boardSize);
  return {
    boardSize,
    snake,
    direction: INITIAL_DIRECTION,
    food: placeFood(snake, boardSize, random),
    score: 0,
    isGameOver: false,
  };
}

export function step(state, random = Math.random) {
  if (state.isGameOver) {
    return state;
  }

  const head = state.snake[0];
  const vector = DIRECTION_VECTORS[state.direction];
  const nextHead = { x: head.x + vector.x, y: head.y + vector.y };

  if (!isInsideBoard(nextHead, state.boardSize)) {
    return { ...state, isGameOver: true };
  }

  const grows = state.food && nextHead.x === state.food.x && nextHead.y === state.food.y;
  const nextBody = grows ? state.snake : state.snake.slice(0, -1);
  const hitsSelf = nextBody.some((segment) => segment.x === nextHead.x && segment.y === nextHead.y);

  if (hitsSelf) {
    return { ...state, isGameOver: true };
  }

  const nextSnake = [nextHead, ...nextBody];
  const nextScore = grows ? state.score + 1 : state.score;
  const nextFood = grows ? placeFood(nextSnake, state.boardSize, random) : state.food;

  return {
    ...state,
    snake: nextSnake,
    score: nextScore,
    food: nextFood,
  };
}
