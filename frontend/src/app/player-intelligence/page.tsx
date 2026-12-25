import { UserRound, Swords } from "lucide-react";
import { EmptyState } from "@/components/ui/empty-state";

export default function PlayerIntelligencePage() {
  return (
    <div className="intelligence-route player-route">
      <header className="route-heading">
        <h1>Player intelligence</h1>
        <p>Follow player participation and agent choices across the competitive record.</p>
      </header>
      <div className="route-intro-line"><span>Planned views</span><p>Series appearances, roster activity and player-level agent distribution.</p></div>
      <div className="route-study-grid">
        <section className="route-study">
          <header><UserRound size={18} /><div><h2>Player participation</h2><p>Series appearances and roster activity</p></div></header>
          <EmptyState icon={UserRound} title="Processed player records are not available yet" description="Player-level comparisons need validated match records and roster participation data." />
        </section>
        <section className="route-study">
          <header><Swords size={18} /><div><h2>Agent use</h2><p>Per-player agent distribution</p></div></header>
          <EmptyState icon={Swords} title="Player agent records are not available yet" description="This view will use player-game appearances once those records are connected." />
        </section>
      </div>
    </div>
  );
}
