import test from "node:test";
import assert from "node:assert/strict";
import {
  createInitialState,
  nextDirection,
  placeFood,
  step,
} from "../snake-logic.js";

function fixedRandom(value) {
  return () => value;
}

test("moves one cell in current direction", () => {
  let state = createInitialState(10, fixedRandom(0));
  const headBefore = state.snake[0];
  state = step(state, fixedRandom(0));
  const headAfter = state.snake[0];

  assert.equal(headAfter.x, headBefore.x + 1);
  assert.equal(headAfter.y, headBefore.y);
});

test("prevents immediate reversal direction", () => {
  assert.equal(nextDirection("right", "left"), "right");
  assert.equal(nextDirection("right", "up"), "up");
});

test("grows and increments score after eating food", () => {
  let state = createInitialState(10, fixedRandom(0));
  const head = state.snake[0];
  state = {
    ...state,
    food: { x: head.x + 1, y: head.y },
  };

  const next = step(state, fixedRandom(0));
  assert.equal(next.snake.length, state.snake.length + 1);
  assert.equal(next.score, 1);
});

test("marks game over on wall collision", () => {
  let state = createInitialState(5, fixedRandom(0));
  state = {
    ...state,
    snake: [{ x: 4, y: 2 }, { x: 3, y: 2 }, { x: 2, y: 2 }],
    direction: "right",
    food: { x: 0, y: 0 },
  };

  const next = step(state, fixedRandom(0));
  assert.equal(next.isGameOver, true);
});

test("food placement avoids snake body", () => {
  const snake = [
    { x: 0, y: 0 },
    { x: 1, y: 0 },
    { x: 2, y: 0 },
  ];
  const food = placeFood(snake, 3, fixedRandom(0));

  assert.notDeepEqual(food, { x: 0, y: 0 });
  assert.notDeepEqual(food, { x: 1, y: 0 });
  assert.notDeepEqual(food, { x: 2, y: 0 });
});
