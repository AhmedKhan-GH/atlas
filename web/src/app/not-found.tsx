import Link from "next/link";
import { SiteFrame } from "@/components/site-frame";

export default function NotFound() {
  return (
    <SiteFrame>
      <div className="atlas-page">
        <article className="atlas-main">
          <h1 className="atlas-title">Not found</h1>
          <p className="atlas-empty">
            There is no page at this address. The <Link href="/">books</Link> list everything Atlas holds.
          </p>
        </article>
      </div>
    </SiteFrame>
  );
}
