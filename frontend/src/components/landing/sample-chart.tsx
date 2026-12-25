import { LandingAnalytics } from "@/components/landing/landing-analytics";
import sampleData from "../../../../data/samples/agent_map_meta_sample.json";

export function SampleChart() {
  return (
    <>
      <LandingAnalytics
        agents={sampleData.agent_frequency.agents.slice(0, 10).map((agent) => ({ name: agent.agent_name, value: agent.appearance_share_pct, count: agent.appearances }))}
        maps={sampleData.map_popularity.maps.map((map) => ({ name: map.map_name, value: map.popularity_pct, count: map.game_count }))}
      />
      <p className="analytics-caveat">Research validation sample from January 2026: 100 series, of which 87 were eligible, with 197 games. It does not represent the full VALORANT meta.</p>
    </>
  );
}
