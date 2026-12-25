import { Users, BarChart3 } from "lucide-react";
import { EmptyState } from "@/components/ui/empty-state";

export default function TeamIntelligencePage() {
  return (
    <div className="intelligence-route team-route">
      <header className="route-heading">
        <h1>Team intelligence</h1>
        <p>Compare team form across series, maps and outcomes.</p>
      </header>
      <div className="route-intro-line"><span>Planned views</span><p>Series results, round performance and per-map records.</p></div>
      <div className="route-study-grid">
        <section className="route-study">
          <header><Users size={18} /><div><h2>Team performance</h2><p>Series outcomes and round-level records</p></div></header>
          <EmptyState icon={Users} title="Processed team records are not available yet" description="This view needs validated match results. The current discovery index contains series metadata." />
        </section>
        <section className="route-study">
          <header><BarChart3 size={18} /><div><h2>Map records</h2><p>Team map selections and win percentages</p></div></header>
          <EmptyState icon={BarChart3} title="Map-level team records are not available yet" description="These comparisons will appear when match processing is connected to this view." />
        </section>
      </div>
    </div>
  );
}
