import Link from "next/link";
import { AtlasCounts } from "@/components/counts";
import { SiteFrame } from "@/components/site-frame";
import { shelfViews } from "@/lib/books";
import { readAtlas } from "@/lib/content";

// The volumes, notes and concepts are read on every request, so an edit shows on the next refresh.
export const dynamic = "force-dynamic";

export default function HomePage() {
  const { volumes, notes, shelves } = readAtlas();
  const views = shelfViews(shelves, volumes, notes);
  return (
    <SiteFrame status={<AtlasCounts volumes={volumes} notes={notes} />}>
      <div className="atlas-page">
        <article className="atlas-main">
          <h1 className="sb-visually-hidden">Atlas</h1>
          <p className="atlas-intro">
            Atlas is Sternbild&rsquo;s knowledge base. It holds notes on single
            ideas and the books that put them in order.
          </p>
          {views.map((shelf) => (
            <section
              key={shelf.title}
              className="atlas-shelf"
              aria-label={shelf.title}
            >
              <h2 className="atlas-heading">{shelf.title}</h2>
              <ul className="sb-list atlas-books">
                {shelf.books.map((book) => (
                  <li key={book.name}>
                    <Link
                      href={`/books/${book.name}`}
                      className="atlas-book-row sb-row"
                    >
                      {book.cover && (
                        // eslint-disable-next-line @next/next/no-img-element
                        <img
                          className="atlas-cover"
                          src={book.cover}
                          alt={book.title}
                          width={700}
                          height={1000}
                        />
                      )}
                      <span className="atlas-book-body">
                        <span className="atlas-book-title sb-row-name">
                          {book.title}
                        </span>
                        {book.description && (
                          <span className="atlas-book-text">
                            {book.description}
                          </span>
                        )}
                        <span className="atlas-book-size">{book.size}</span>
                        {book.total > 0 && (
                          <>
                            <span
                              className="atlas-progress"
                              role="img"
                              aria-label={`${book.written} of ${book.total} sections written`}
                            >
                              <span
                                className="atlas-progress-fill"
                                style={{
                                  width: `${((100 * book.written) / book.total).toFixed(1)}%`,
                                }}
                              />
                            </span>
                            <span className="atlas-progress-label">
                              {book.written} of {book.total} sections written
                            </span>
                          </>
                        )}
                      </span>
                    </Link>
                  </li>
                ))}
              </ul>
            </section>
          ))}
          {!views.length && (
            <p className="atlas-empty">
              There are no books yet. Add a volume to the volumes folder and
              list it in volumes/shelves.yml; the README describes the format.
            </p>
          )}
        </article>
      </div>
    </SiteFrame>
  );
}
