import assert from "node:assert/strict";
import { test } from "node:test";
import { GROUPING_THRESHOLD, groupSources } from "../src/lib/sources.ts";

const make = (codes: string[]) => codes.map((code) => ({ code }));

test("leaves a source list at or under the threshold flat", () => {
  const codes = Array.from({ length: GROUPING_THRESHOLD }, (_, i) => `A${i}`);
  assert.equal(groupSources(make(codes)), null);
  assert.notEqual(groupSources(make([...codes, "B1"])), null);
});

test("groups a long list by first letter, A to Z, with counts and codes sorted", () => {
  const filler = Array.from({ length: GROUPING_THRESHOLD }, (_, i) => `Z${String(i).padStart(2, "0")}`);
  const groups = groupSources(make(["Gurnee2023b", "Elhage2021", "Gurnee2023a", "elhage2022", ...filler]))!;
  assert.deepEqual(groups.map((g) => g.letter), ["E", "G", "Z"]);
  assert.deepEqual(groups.map((g) => g.entries.length), [2, 2, GROUPING_THRESHOLD]);
  assert.deepEqual(groups[1]!.entries.map((e) => e.code), ["Gurnee2023a", "Gurnee2023b"]);
  assert.deepEqual(groups[0]!.entries.map((e) => e.code), ["Elhage2021", "elhage2022"]);
});
