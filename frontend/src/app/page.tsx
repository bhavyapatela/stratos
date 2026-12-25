import Link from "next/link";
import { HeroVideo } from "@/components/landing/hero-video";
import { MarketingShell } from "@/components/landing/marketing-shell";
import { ModuleList } from "@/components/landing/module-list";
import { SampleChart } from "@/components/landing/sample-chart";

export default function LandingPage() {
  return (
    <MarketingShell>
      <HeroVideo>
        <h1>VALORANT competitive intelligence</h1>
        <p>Research agent and map picks from competitive match data. Team and player analysis is planned.</p>
        <div className="hero-actions">
          <Link href="/overview" className="primary-cta">Explore the platform</Link>
          <a href="#analytics" className="secondary-cta">View sample research</a>
        </div>
      </HeroVideo>

      <section className="analytics-section" id="analytics">
        <div className="analytics-intro" data-reveal>
          <h2>Agent and map results</h2>
          <p>The top seven agents and maps by share in a January 2026 sample. <Link href="/analytics" className="text-link">See how it is measured</Link></p>
        </div>
        <SampleChart />
      </section>

      <section className="platform-section" id="platform">
        <div className="platform-intro" data-reveal>
          <h2>Three ways to study competition</h2>
          <p>Meta intelligence has a sample to explore today. Team and player views are planned.</p>
        </div>
        <ModuleList />
      </section>
    </MarketingShell>
  );
}
