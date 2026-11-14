// Copies the pinned Sternbild release from vendor/ into public/, after checking it against its checksums.
// The release's CSS reaches its fonts at ../../assets/fonts/, so the copy keeps that shape:
//   public/sternbild/design/1.0.0/sternbild.css
//   public/sternbild/assets/fonts/
// The target folder is ignored by git. This follows Compass's apps/web/scripts/sync-assets.mjs.
import { createHash } from "node:crypto";
import { cp, mkdir, readFile, readdir } from "node:fs/promises";
import path from "node:path";

export const STERNBILD_VERSION = "1.0.0";

const web = path.resolve(import.meta.dirname, "..");
const release = path.join(web, "vendor/sternbild", STERNBILD_VERSION);
const target = path.join(web, "public/sternbild");

/** Checks every file named in a folder's SHA256SUMS. */
async function verify(folder) {
  const sums = await readFile(path.join(folder, "SHA256SUMS"), "utf8");
  for (const line of sums.split("\n").filter(Boolean)) {
    const [expected, name] = line.split(/\s+/);
    const actual = createHash("sha256")
      .update(await readFile(path.join(folder, name)))
      .digest("hex");
    if (actual !== expected) throw new Error(`${path.relative(web, path.join(folder, name))} does not match its checksum.`);
  }
}

await verify(release);
const design = path.join(target, "design", STERNBILD_VERSION);
const fonts = path.join(target, "assets/fonts");
await mkdir(design, { recursive: true });
await mkdir(fonts, { recursive: true });
for (const name of ["sternbild.css", "tokens.json"]) await cp(path.join(release, name), path.join(design, name));
for (const name of await readdir(path.join(release, "fonts")))
  await cp(path.join(release, "fonts", name), path.join(fonts, name));
