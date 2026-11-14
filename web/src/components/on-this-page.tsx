"use client";
import { useEffect, useRef, useState } from "react";
import { Label } from "@compass-ui";

export type ContentsEntry = { id: string; label: string; depth: number };

/** How far below the top of the window a heading counts as the one being read: the command bar and a margin. */
const READING_LINE = 96;

/**
 * The contents of the page beside it. The entry for the part being read is marked in bronze and kept in view while
 * the page scrolls.
 */
export function OnThisPage({ entries }: { entries: ContentsEntry[] }) {
  const [active, setActive] = useState(entries[0]?.id);
  const list = useRef<HTMLElement>(null);

  useEffect(() => {
    let frame = 0;
    const update = () => {
      frame = 0;
      let current = entries[0]?.id;
      for (const entry of entries) {
        const element = document.getElementById(entry.id);
        if (element && element.getBoundingClientRect().top <= READING_LINE) current = entry.id;
      }
      setActive(current);
    };
    const schedule = () => {
      if (!frame) frame = requestAnimationFrame(update);
    };
    update();
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    return () => {
      window.removeEventListener("scroll", schedule);
      window.removeEventListener("resize", schedule);
      if (frame) cancelAnimationFrame(frame);
    };
  }, [entries]);

  useEffect(() => {
    const container = list.current;
    const link = container?.querySelector<HTMLElement>('[aria-current="location"]');
    if (!container || !link) return;
    const top = link.offsetTop - container.offsetTop;
    if (top < container.scrollTop) container.scrollTop = top - 8;
    else if (top + link.offsetHeight > container.scrollTop + container.clientHeight)
      container.scrollTop = top + link.offsetHeight - container.clientHeight + 8;
  }, [active]);

  if (!entries.length) return null;
  return (
    <nav className="atlas-contents" aria-label="On this page" ref={list}>
      <Label className="atlas-contents-title">On this page</Label>
      <ul>
        {entries.map((entry) => (
          <li key={entry.id} data-depth={entry.depth}>
            <a href={`#${entry.id}`} aria-current={entry.id === active ? "location" : undefined}>
              {entry.label}
            </a>
          </li>
        ))}
      </ul>
    </nav>
  );
}
