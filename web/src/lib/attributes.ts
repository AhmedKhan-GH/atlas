/** Pandoc attributes, `{#id .class key=value key="a value"}`, and Pandoc's automatic identifiers. */

export type Attributes = { id: string; classes: string[]; pairs: Record<string, string> };

const TOKEN = /\s*(#[^\s}]+|\.[^\s}]+|[\w-]+=(?:"(?:[^"\\]|\\.)*"|'[^']*'|[^\s}]+)|[^\s}]+)/y;

/** The attributes between the braces (the braces themselves are optional). */
export function parseAttributes(raw: string): Attributes {
  const inner = raw.trim().replace(/^\{/, "").replace(/\}$/, "");
  const out: Attributes = { id: "", classes: [], pairs: {} };
  TOKEN.lastIndex = 0;
  for (let match = TOKEN.exec(inner); match; match = TOKEN.exec(inner)) {
    const token = match[1] ?? "";
    if (token.startsWith("#")) out.id = token.slice(1);
    else if (token.startsWith(".")) out.classes.push(token.slice(1));
    else if (token.includes("=")) {
      const at = token.indexOf("=");
      let value = token.slice(at + 1);
      if (/^".*"$/s.test(value)) value = value.slice(1, -1).replace(/\\(.)/g, "$1");
      else if (/^'.*'$/s.test(value)) value = value.slice(1, -1);
      out.pairs[token.slice(0, at)] = value;
    } else out.classes.push(token);
  }
  return out;
}

/**
 * Pandoc's identifier for a heading: lower case, only letters, digits, `_`, `-` and `.`, spaces as hyphens, and
 * nothing before the first letter. "1. First designs" gives "first-designs", as on the Quarto site.
 */
export function pandocSlug(text: string): string {
  const slug = text
    .toLowerCase()
    .replace(/[^\p{L}\p{N}_\-.\s]/gu, "")
    .trim()
    .replace(/\s+/g, "-")
    .replace(/^[^\p{L}]+/u, "");
  return slug || "section";
}

/** Hands out identifiers, adding -1, -2 and so on to repeats, as Pandoc does. */
export function slugger(): (text: string) => string {
  const seen = new Map<string, number>();
  return (text) => {
    const base = pandocSlug(text);
    const count = seen.get(base);
    seen.set(base, (count ?? 0) + 1);
    return count === undefined ? base : `${base}-${count}`;
  };
}
