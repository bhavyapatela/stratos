import Link from "next/link";
import { LandingAnalytics } from "@/components/landing/landing-analytics";
import sampleData from "../../../../data/samples/agent_map_meta_sample.json";

export default function MetaIntelligencePage() {
  return (
    <div className="intelligence-route meta-route">
      <header className="route-heading">
        <h1>Meta intelligence</h1>
        <p>Explore agent appearances and map picks in the current validation sample.</p>
      </header>
      <div className="route-summary">
        <p>This example covers 100 series from January 2026. It is descriptive and does not represent the full VALORANT meta.</p>
        <Link href="/research" className="route-inline-link">Data scope and method</Link>
      </div>
      <LandingAnalytics
        agents={sampleData.agent_frequency.agents.map((agent) => ({ name: agent.agent_name, value: agent.appearance_share_pct, count: agent.appearances }))}
        maps={sampleData.map_popularity.maps.map((map) => ({ name: map.map_name, value: map.popularity_pct, count: map.game_count }))}
      />
      <p className="route-footnote">The sample contains 87 eligible series and 197 games. Percentages use the selected view’s denominator.</p>
    </div>
  );
}
