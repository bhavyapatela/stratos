import { Database, Radio, Calendar, History, Swords, Users, UserRound } from "lucide-react";
import { PageHeader } from "@/components/layout/page-header";
import { StatCard } from "@/components/dashboard/stat-card";
import { ModuleCard } from "@/components/dashboard/module-card";
import { ActivityFeed } from "@/components/dashboard/activity-feed";
import { SeriesTrendChart } from "@/components/dashboard/series-trend-chart";
import { Badge } from "@/components/ui/badge";
import { VERIFIED_DISCOVERY } from "@/lib/constants";

export default function OverviewPage() {
  return (
    <div>
      <PageHeader
        title="Overview"
        subtitle="VALORANT Competitive Intelligence & Performance Research"
      />

      <section className="mb-8">
        <div className="mb-3.5 flex items-center gap-2.5">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            Dataset Status
          </h2>
          <Badge variant="accent">Verified discovery</Badge>
        </div>
        <div className="grid grid-cols-1 items-stretch gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard
            icon={Radio}
            label="GRID API Connection"
            value="Connected"
            caption="Central Data & Series State verified"
          />
          <StatCard
            icon={Database}
            label="VALORANT Series"
            value={VERIFIED_DISCOVERY.accessibleSeries.toLocaleString()}
            caption="Series in GRID index, not analyzed matches"
          />
          <StatCard
            icon={History}
            label="Historical Coverage"
            value={`Since ${VERIFIED_DISCOVERY.historicalCoverageStart}`}
            caption="Earliest accessible series schedule"
          />
          <StatCard
            icon={Calendar}
            label="Last Data Discovery"
            value={VERIFIED_DISCOVERY.lastDiscoveryDate}
            caption="Most recent discovery run"
          />
        </div>
      </section>

      <section className="mb-8">
        <h2 className="mb-3.5 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
          Research Modules
        </h2>
        <div className="grid grid-cols-1 items-stretch gap-4 sm:grid-cols-3">
          <ModuleCard
            icon={Swords}
            title="Meta Intelligence"
            description="Agent composition and map trends across the accessible dataset."
            href="/meta-intelligence"
          />
          <ModuleCard
            icon={Users}
            title="Team Intelligence"
            description="Team performance, map statistics and series outcomes."
            href="/team-intelligence"
          />
          <ModuleCard
            icon={UserRound}
            title="Player Intelligence"
            description="Player participation, agent usage and series involvement."
            href="/player-intelligence"
          />
        </div>
      </section>

      <section className="grid grid-cols-1 gap-4 lg:grid-cols-5">
        <div className="lg:col-span-3">
          <SeriesTrendChart />
        </div>
        <div className="lg:col-span-2">
          <ActivityFeed />
        </div>
      </section>
    </div>
  );
}
