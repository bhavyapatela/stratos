import type { Metadata } from "next";
import Link from "next/link";
import { MarketingShell } from "@/components/landing/marketing-shell";
import { VERIFIED_DISCOVERY } from "@/lib/constants";

export const metadata: Metadata = { title: "About | STRATOS" };

export default function AboutPage() {
  return (
    <MarketingShell>
      <section className="platform-section public-page">
        <div className="platform-intro">
          <h1>About STRATOS</h1>
          <p>STRATOS brings public match records into one place for researchers, analysts and fans studying VALORANT competition.</p>
        </div>
        <div className="public-facts" data-reveal>
          <div><h2>{VERIFIED_DISCOVERY.accessibleSeries.toLocaleString("en-US")}</h2><p>VALORANT series in GRID’s index, including scheduled and test series. This is not a count of analyzed matches.</p></div>
          <div><h2>2022–2026</h2><p>Index checked {VERIFIED_DISCOVERY.lastDiscoveryDate}. It ran from {VERIFIED_DISCOVERY.earliestSeriesDate} to scheduled matches on {VERIFIED_DISCOVERY.latestSeriesDate}.</p></div>
          <div><h2>In progress</h2><p>Analytics use a validation sample while historical coverage expands.</p></div>
        </div>
        <div className="public-prose" data-reveal>
          <h2>How the data is collected</h2>
          <p>STRATOS uses GRID Open Access match records from the Central Data and Series State APIs.</p>
          <Link href="/research" className="text-link">Read the data notes</Link>
        </div>
      </section>
    </MarketingShell>
  );
}
