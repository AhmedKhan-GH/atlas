import type { CoverSpec } from "@/lib/content";

/**
 * Left side-bearings (xMin / 1000 UPM) of IBM Plex Sans Condensed Regular,
 * matching VectorCraft's ink alignment to x = 54 pt in cover.py.
 */
const PLEX_LSB_EM: Readonly<Record<string, number>> = {
  "!": 0.07, '"': 0.076, "#": 0.051, "$": 0.048, "%": 0.058, "&": 0.064,
  "'": 0.076, "(": 0.072, ")": -0.005, "*": 0.026, "+": 0.06, ",": 0.035,
  "-": 0.06, ".": 0.065, "/": 0.008, "0": 0.052, "1": 0.054, "2": 0.063,
  "3": 0.037, "4": 0.034, "5": 0.067, "6": 0.057, "7": 0.061, "8": 0.051,
  "9": 0.057, ":": 0.07, ";": 0.04, "<": 0.082, "=": 0.06, ">": 0.082,
  "?": 0.02, "@": 0.055, "A": 0.021, "B": 0.083, "C": 0.052, "D": 0.083,
  "E": 0.083, "F": 0.083, "G": 0.052, "H": 0.083, "I": 0.053, "J": 0.023,
  "K": 0.083, "L": 0.083, "M": 0.082, "N": 0.083, "O": 0.052, "P": 0.083,
  "Q": 0.052, "R": 0.083, "S": 0.037, "T": 0.021, "U": 0.078, "V": 0.019,
  "W": 0.019, "X": 0.021, "Y": 0.011, "Z": 0.033, "[": 0.083, "\\": 0.037,
  "]": 0.053, "^": 0.043, "_": 0.027, "`": 0.166, "a": 0.039, "b": 0.076,
  "c": 0.041, "d": 0.044, "e": 0.041, "f": 0.026, "g": 0.037, "h": 0.076,
  "i": 0.067, "j": 0, "k": 0.076, "l": 0.076, "m": 0.076, "n": 0.076,
  "o": 0.041, "p": 0.076, "q": 0.044, "r": 0.076, "s": 0.032, "t": 0.026,
  "u": 0.071, "v": 0.016, "w": 0.027, "x": 0.019, "y": 0.016, "z": 0.03,
  "{": 0.02, "|": 0.112, "}": 0.053, "~": 0.051,
};

function plexLsbEm(value: string): number {
  const first = value[0];
  return first !== undefined ? (PLEX_LSB_EM[first] ?? 0) : 0;
}

export function coverTextX(shortTitle: string, subtitle: string, overshoot: number): { titleX: number; subtitleX: number } {
  return {
    titleX: Number((54 - overshoot - plexLsbEm(shortTitle) * 54).toFixed(4)),
    subtitleX: Number((54 - plexLsbEm(subtitle) * 13).toFixed(4)),
  };
}

/**
 * Composed 504 x 720 pt Atlas book cover: warm night ground, figure-only SVG,
 * IBM Plex Sans Condensed title and from-line, rule, and equal-cap-height
 * Sternbild and Atlas wordmarks synced into /brand/.
 */
export function Cover({
  spec,
  title,
  className = "atlas-cover",
}: {
  spec: CoverSpec;
  title: string;
  className?: string;
}) {
  const { titleX, subtitleX } = coverTextX(spec.shortTitle, spec.subtitle, spec.overshoot);
  return (
    <svg className={className} viewBox="0 0 504 720" role="img" aria-label={title}>
      <rect width="504" height="720" fill="#181715" />
      <image href={`/covers/figures/${spec.figure}.svg`} x="0" y="0" width="504" height="720" />
      <text
        x={titleX}
        y={108}
        fill="#e8e0d0"
        fontFamily='"IBM Plex Sans Condensed", sans-serif'
        fontSize={54}
        fontWeight={400}
        letterSpacing={0}
        style={{ fontKerning: "normal", fontFeatureSettings: '"kern" 1' }}
      >
        {spec.shortTitle}
      </text>
      {spec.subtitle && (
        <text
          x={subtitleX}
          y={132}
          fill="#c1baaa"
          fontFamily='"IBM Plex Sans Condensed", sans-serif'
          fontSize={13}
          fontWeight={400}
          letterSpacing={0}
          style={{ fontKerning: "normal", fontFeatureSettings: '"kern" 1' }}
        >
          {spec.subtitle}
        </text>
      )}
      <line x1="54" y1="638" x2="450" y2="638" stroke="#4b4945" strokeWidth="0.5" />
      <image href="/brand/sternbild-wordmark.svg" x="54" y="656.796" width="80.99" height="9.308" />
      <image href="/brand/atlas-wordmark.svg" x="414.965" y="656.9" width="35.035" height="9.1" />
    </svg>
  );
}
