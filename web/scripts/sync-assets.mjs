// Fetches the pinned hosted Sternbild and Atlas brand SVGs into public/brand/ (gitignored)
// before dev and build, verifying each file against its SHA-256 digest.
import { createHash } from "node:crypto";
import { mkdir, readFile, rename, writeFile } from "node:fs/promises";
import { existsSync } from "node:fs";
import path from "node:path";

export const ASSETS_BASE_URL = "https://sternbild-org.github.io/organization/assets";

export const BRAND_SVGS = {
  "sternbild-logo.svg": "dccea146746ea5a196092ee0b918c4720369b179be3a84889962960db50637ca",
  "sternbild-wordmark.svg": "28fbf5fe2d0d92b6b7b09fb22ebbd28e002ab63b7e2e9508662c3bb5560078da",
  "atlas-icon-minerals.svg": "08de66d4d228adb1a8d1272bbb9036dda22194373050ea75c540eefd9c0cb5dc",
  "atlas-wordmark.svg": "1db44862e73397683efc2185279a51f973b7d274f4678c9dc0ddb76d5eab2052",
};

const web = path.resolve(import.meta.dirname, "..");
const target = path.join(web, "public/brand");
const localSource = process.env.STERNBILD_ASSETS_DIR?.trim();

function sha256(buffer) {
  return createHash("sha256").update(buffer).digest("hex");
}

async function readAsset(name) {
  if (localSource) {
    const file = path.join(localSource, name);
    return await readFile(file);
  }
  const response = await fetch(`${ASSETS_BASE_URL}/${name}`);
  if (!response.ok) {
    throw new Error(`Failed to fetch ${ASSETS_BASE_URL}/${name}: HTTP ${response.status}`);
  }
  return Buffer.from(await response.arrayBuffer());
}

await mkdir(target, { recursive: true });

for (const [name, expected] of Object.entries(BRAND_SVGS)) {
  const dest = path.join(target, name);
  if (existsSync(dest)) {
    const existing = await readFile(dest);
    if (sha256(existing) === expected) continue;
  }
  const data = await readAsset(name);
  const actual = sha256(data);
  if (actual !== expected) {
    throw new Error(`${name}: SHA-256 mismatch (expected ${expected}, got ${actual})`);
  }
  const tmp = path.join(target, `.${name}.${process.pid}.tmp`);
  await writeFile(tmp, data);
  await rename(tmp, dest);
}
