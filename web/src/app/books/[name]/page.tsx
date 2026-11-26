import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Fragment, type CSSProperties } from "react";
import { StatusItem } from "@compass-ui";
import { SourceGroups } from "@/components/source-groups";
import { OnThisPage } from "@/components/on-this-page";
import { SiteFrame } from "@/components/site-frame";
import { bookView, type ChapterView, type LessonView } from "@/lib/books";
import { atlasRoot, chapterCount, coverSrc, findVolume, loadNotes, plural, sections, writtenSections } from "@/lib/content";
import { renderInline, renderMarkdown } from "@/lib/markdown";
import { groupSources, sourceAnchor } from "@/lib/sources";

export const dynamic = "force-dynamic";

type Props = { params: Promise<{ name: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const volume = findVolume(atlasRoot(), (await params).name);
  return { title: volume?.title ?? "Not found" };
}

export default async function BookPage({ params }: Props) {
  const root = atlasRoot();
  const volume = findVolume(root, (await params).name);
  if (!volume) notFound();
  const notes = loadNotes(root);
  const book = bookView(volume, notes);
  const rows = volume.sources.map((source) => ({
    code: source.code,
    html: renderInline(source.reference),
    anchor: sourceAnchor(source.code),
  }));
  const groups = groupSources(rows);
  const cover = coverSrc(volume.name);
  const known = new Set(volume.sources.map((source) => source.code));
  return (
    <SiteFrame
      status={
        <>
          <StatusItem>{plural(chapterCount(volume), "chapter")}</StatusItem>
          <StatusItem>{plural(sections(volume).length, "section")}</StatusItem>
          <StatusItem>{writtenSections(volume, notes)} written</StatusItem>
        </>
      }
    >
      <div className="atlas-page" data-contents="">
        <article className="atlas-main atlas-book" style={{ "--atlas-number-width": `${book.numberWidth}ch` } as CSSProperties}>
          <div className="atlas-book-head">
            {cover && (
              // eslint-disable-next-line @next/next/no-img-element
              <img className="atlas-cover" src={cover} alt={volume.title} width={700} height={1000} />
            )}
            <div className="atlas-book-intro">
              <h1 className="atlas-title">{volume.title}</h1>
              {volume.subtitle && <p className="atlas-subtitle">{volume.subtitle}</p>}
              {volume.preface && (
                <div className="atlas-prose" dangerouslySetInnerHTML={{ __html: renderMarkdown(volume.preface) }} />
              )}
            </div>
          </div>
          {volume.sources.length > 0 && (
            <section className="atlas-sources-section">
              <h2 id="sources" className="atlas-heading">
                Sources
              </h2>
              {groups ? (
                <SourceGroups groups={groups} />
              ) : (
                <table className="atlas-sources">
                  <thead>
                    <tr>
                      <th scope="col">Code</th>
                      <th scope="col">Book</th>
                    </tr>
                  </thead>
                  <tbody>
                    {volume.sources.map((source) => (
                      <tr key={source.code} id={sourceAnchor(source.code)}>
                        <td className="atlas-source-code">{source.code}</td>
                        <td dangerouslySetInnerHTML={{ __html: renderInline(source.reference) }} />
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </section>
          )}
          {volume.reading && (
            <div className="atlas-prose" dangerouslySetInnerHTML={{ __html: renderMarkdown(volume.reading) }} />
          )}
          {book.parts.map((part) => (
            <section key={part.id} className="atlas-part">
              <h2 id={part.id} className="atlas-heading atlas-part-title">
                {part.heading}
              </h2>
              {part.purpose && <p className="atlas-part-purpose">{part.purpose}</p>}
              {part.chapters.map((chapter) => (
                <ChapterBlock key={chapter.id} chapter={chapter} level={3} known={known} />
              ))}
            </section>
          ))}
          {book.chapters.map((chapter) => (
            <ChapterBlock key={chapter.id} chapter={chapter} level={2} known={known} />
          ))}
        </article>
        <aside className="atlas-aside">
          <OnThisPage entries={book.contents} />
        </aside>
      </div>
    </SiteFrame>
  );
}

function ChapterBlock({ chapter, level, known }: { chapter: ChapterView; level: 2 | 3; known: Set<string> }) {
  const Heading = level === 2 ? "h2" : "h3";
  return (
    <section className="atlas-chapter" data-level={level}>
      <Heading id={chapter.id} className="atlas-chapter-title">
        {chapter.heading}
      </Heading>
      {chapter.sources && (
        <p className="atlas-chapter-sources">
          <SourceCodes text={chapter.sources} known={known} />
        </p>
      )}
      {chapter.opening && (
        <div className="atlas-prose atlas-chapter-opening" dangerouslySetInnerHTML={{ __html: renderMarkdown(chapter.opening) }} />
      )}
      {(chapter.lessons.length > 0 || chapter.notes.length > 0) && (
        <ul className="sb-list atlas-lessons">
          {chapter.lessons.map((lesson) => (
            <Lesson key={lesson.id} lesson={lesson} known={known} />
          ))}
          {chapter.notes.map((note) => (
            <li key={note.id} className="atlas-lesson">
              <Link href={`/notes/${note.id}`} className="atlas-lesson-title">
                {note.title}
              </Link>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

function Lesson({ lesson, known }: { lesson: LessonView; known: Set<string> }) {
  return (
    <li id={lesson.id} className="atlas-lesson">
      {lesson.number && <span className="atlas-lesson-number">{lesson.number}</span>}
      <span className="atlas-lesson-body">
        {lesson.languages.map((language) => (
          <span key={language} className="atlas-language" data-language={language.toLowerCase()}>
            {language}
          </span>
        ))}
        {lesson.href ? (
          <Link href={lesson.href} className="atlas-lesson-title">
            {lesson.title}
          </Link>
        ) : (
          <span className="atlas-lesson-title">{lesson.title}</span>
        )}
        {lesson.summary && <span className="atlas-lesson-summary">{lesson.summary}</span>}
        {lesson.sources && (
          <span className="atlas-lesson-sources">
            <SourceCodes text={lesson.sources} known={known} />
          </span>
        )}
        {lesson.tags.map((tag) => (
          <span key={tag} className="atlas-tag">
            {tag}
          </span>
        ))}
        {lesson.planned && <span className="atlas-planned">planned</span>}
      </span>
    </li>
  );
}

/** A line of source codes joined by " · ", each code that has an entry in the Sources list linking to it. */
function SourceCodes({ text, known }: { text: string; known: Set<string> }) {
  return text.split(" · ").map((code, index) => (
    <Fragment key={index}>
      {index > 0 && " · "}
      {known.has(code) ? <a href={`#${sourceAnchor(code)}`}>{code}</a> : code}
    </Fragment>
  ));
}
