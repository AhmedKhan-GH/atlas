import fs from "node:fs";
import path from "node:path";
import { atlasRoot } from "@/lib/content";

const TYPES: Record<string, string> = {
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".pdf": "application/pdf",
};

/**
 * The figures that figures/*.py draw into figures/out. Notes name a figure without its extension
 * (/figures/out/gradient-descent-path), and the site shows the SVG, as the Quarto site did.
 */
export async function GET(_request: Request, { params }: { params: Promise<{ name: string }> }) {
  const { name } = await params;
  if (!/^[\w.-]+$/.test(name) || name.startsWith(".")) return new Response("Not found", { status: 404 });
  const folder = path.join(atlasRoot(), "figures", "out");
  const file = [name, `${name}.svg`].map((candidate) => path.join(folder, candidate)).find((candidate) => {
    const type = TYPES[path.extname(candidate).toLowerCase()];
    return type && fs.existsSync(candidate) && fs.statSync(candidate).isFile();
  });
  if (!file) return new Response("Not found", { status: 404 });
  return new Response(fs.readFileSync(file), {
    headers: { "Content-Type": TYPES[path.extname(file).toLowerCase()]!, "Cache-Control": "no-store" },
  });
}
