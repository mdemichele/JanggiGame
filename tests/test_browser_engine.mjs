// Runs the rules inside index.html against the same reference games as the Python engine.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

const read = (path) => readFileSync(new URL(path, import.meta.url), "utf8");
const engine = read("../index.html").match(/<script id="engine">([\s\S]*?)<\/script>/)[1];
const Janggi = new Function(engine + "; return Janggi;")();
const games = JSON.parse(read("./reference_games.json"));

for (const [number, reference] of games.entries()) {
  test(`reference game ${number}: ${reference.result}`, () => {
    const game = new Janggi();
    const expected = new Map(reference.legal);
    for (let ply = 0; ply <= reference.moves.length; ply++) {
      if (expected.has(ply)) {
        assert.deepEqual(game.legalMoves().map((m) => m.join("")).sort(), [...expected.get(ply)].sort(), `move ${ply}`);
      }
      if (ply < reference.moves.length) assert.ok(game.move(...reference.moves[ply].match(/[a-i]\d+/g)), `move ${ply}`);
    }
    assert.equal(game.state, reference.result);
  });
}

test("refuses illegal moves and changes nothing", () => {
  const game = new Janggi();
  for (const [from, to] of [["a10", "a1"], ["i7", "e2"], ["a4", "a5"], ["e5", "e6"], ["b8", "b7"]]) assert.equal(game.move(from, to), false);
  assert.equal(game.turn, "blue");
  assert.equal(game.board.size, 32);
});
