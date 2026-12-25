import type { Metadata } from "next";
import Link from "next/link";
import { MarketingShell } from "@/components/landing/marketing-shell";
import { SampleChart } from "@/components/landing/sample-chart";

export const metadata: Metadata = { title: "Sample analytics | STRATOS" };

export default function AnalyticsPage() {
  return (
    <MarketingShell>
      <section className="analytics-section public-page">
        <div className="analytics-intro">
          <h1>Agent and map results</h1>
          <p>Each bar shows a share and its count. Choose agents or maps, and move the minimum-share control to filter. The chart lists up to seven results.</p>
        </div>
        <SampleChart />
        <div className="public-facts" data-reveal>
          <div><h2>Agent appearances</h2><p>An agent’s appearances as a share of all player-game appearances with a recorded agent.</p></div>
          <div><h2>Map picks</h2><p>Games played on a map as a share of games with a recorded map.</p></div>
        </div>
        <p className="public-next"><Link href="/meta-intelligence" className="primary-cta">Open meta intelligence</Link></p>
      </section>
    </MarketingShell>
  );
}
