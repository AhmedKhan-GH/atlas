import path from "node:path";
import type { NextConfig } from "next";

// The pages of the old Quarto site ended in .html. Those addresses still lead to the same pages.
const quartoAddresses = [
  { source: "/index.html", destination: "/", permanent: false },
  { source: "/notes.html", destination: "/notes", permanent: false },
  { source: "/books/index.html", destination: "/", permanent: false },
  { source: "/books/:name.html", destination: "/books/:name", permanent: false },
  { source: "/notes/:id.html", destination: "/notes/:id", permanent: false },
  { source: "/browse/:page.html", destination: "/browse/:page", permanent: false },
];

const nextConfig: NextConfig = {
  // The app reads ../volumes and ../notes, so file tracing starts at the repository root.
  outputFileTracingRoot: path.resolve(import.meta.dirname, ".."),
  // The repository keeps no rules for agents, and Next must not write any.
  agentRules: false,
  devIndicators: false,
  images: { unoptimized: true },
  async redirects() {
    return [{ source: "/books", destination: "/", permanent: false }, ...quartoAddresses];
  },
};

export default nextConfig;
