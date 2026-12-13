import { CheckCircle2, AlertTriangle } from "lucide-react";
import { PageHeader } from "@/components/layout/page-header";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { VERIFIED_DISCOVERY } from "@/lib/constants";

const DATA_CATEGORIES = [
  { name: "Central Data (Series Metadata)", detail: "Series, tournaments, stages, teams, scheduling" },
  { name: "Series State (Live/Completed)", detail: "Team scores, kills/deaths, game-level results" },
  { name: "Pagination & Ordering", detail: "Cursor-based pagination, StartTimeScheduled ordering" },
];

const LIMITATIONS = [
  "Figures reflect discovery results, not fully processed or validated match records.",
  "Series State has been verified against a single completed series; broader coverage is unconfirmed.",
  "Player- and agent-level analytics require a processing pipeline not yet implemented.",
];

export default function ResearchPage() {
  return (
    <div>
      <PageHeader
        title="Research / Data Sources"
        subtitle="Current data source connectivity and known limitations"
      />

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <div>
              <CardTitle>GRID Open Access</CardTitle>
              <CardDescription>Central Data & Series State GraphQL APIs</CardDescription>
            </div>
            <Badge variant="success">
              <CheckCircle2 className="h-3 w-3" /> Connected
            </Badge>
          </CardHeader>
          <CardContent>
            <p className="mb-4 text-xs font-medium uppercase tracking-wider text-muted-foreground">
              Available Data Categories
            </p>
            <ul className="space-y-3">
              {DATA_CATEGORIES.map((category) => (
                <li key={category.name} className="flex items-start gap-3">
                  <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-success" strokeWidth={2} />
                  <div>
                    <p className="text-[13px] font-medium text-foreground">{category.name}</p>
                    <p className="text-xs text-muted-foreground">{category.detail}</p>
                  </div>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Historical Coverage</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <p className="text-[11px] uppercase tracking-wider text-muted-foreground">Earliest Series</p>
              <p className="text-sm font-medium text-foreground">{VERIFIED_DISCOVERY.earliestSeriesDate}</p>
            </div>
            <div>
              <p className="text-[11px] uppercase tracking-wider text-muted-foreground">Latest Scheduled</p>
              <p className="text-sm font-medium text-foreground">{VERIFIED_DISCOVERY.latestSeriesDate}</p>
            </div>
            <div>
              <p className="text-[11px] uppercase tracking-wider text-muted-foreground">Accessible Series</p>
              <p className="text-sm font-medium text-foreground">
                {VERIFIED_DISCOVERY.accessibleSeries.toLocaleString()}
              </p>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card className="mt-4">
        <CardHeader>
          <div>
            <CardTitle>Known Data Limitations</CardTitle>
            <CardDescription>Constraints to account for in downstream research</CardDescription>
          </div>
        </CardHeader>
        <CardContent>
          <ul className="space-y-3">
            {LIMITATIONS.map((limitation) => (
              <li key={limitation} className="flex items-start gap-3">
                <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-warning" strokeWidth={2} />
                <p className="text-[13px] text-muted-foreground">{limitation}</p>
              </li>
            ))}
          </ul>
        </CardContent>
      </Card>
    </div>
  );
}
