import assert from "node:assert/strict";
import test from "node:test";
import { vivaConflictMessage } from "../frontend_M09_AI_Research_Viva/src/lib/vivaConflict.ts";

test("names the round missing an approved question", () => {
  for (const title of ["Your project", "A project you describe"]) {
    const message = vivaConflictMessage(`${title} needs an approved question before this viva can start.`);
    assert.ok(message.includes(title));
    assert.match(message, /needs an approved question/);
  }
});

test("an empty question bank affects the whole viva", () => {
  const message = vivaConflictMessage("The viva needs reviewed questions, and none are approved yet. Check back after review.");
  assert.match(message, /No viva questions are approved yet/);
});

test("unrelated conflicts still prompt a refresh", () => {
  assert.match(vivaConflictMessage("Session changed"), /Refresh/);
});
