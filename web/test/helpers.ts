import path from "node:path";

/** A small Atlas for the tests: one book of one part, two written notes and a planned section. */
export const FIXTURE = path.resolve(import.meta.dirname, "fixtures/atlas");

/** The Atlas repository itself, whose volumes the site shows. */
export const REPOSITORY = path.resolve(import.meta.dirname, "../..");
