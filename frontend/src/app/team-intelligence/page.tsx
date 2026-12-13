import { Users, BarChart3 } from "lucide-react";
import { PageHeader } from "@/components/layout/page-header";
import { Card, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";

export default function TeamIntelligencePage() {
  return (
    <div>
      <PageHeader
        title="Team Intelligence"
        subtitle="Team performance and map statistics across accessible series"
      />

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <div>
              <CardTitle>Team Performance</CardTitle>
              <CardDescription>Series outcomes and round-level performance</CardDescription>
            </div>
            <Users className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <EmptyState
            icon={Users}
            title="No processed data available yet"
            description="Team performance analytics require processed match data, which has not been generated for this dataset."
          />
        </Card>

        <Card>
          <CardHeader>
            <div>
              <CardTitle>Map Statistics</CardTitle>
              <CardDescription>Per-team map pick rates and win percentages</CardDescription>
            </div>
            <BarChart3 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <EmptyState
            icon={BarChart3}
            title="No processed data available yet"
            description="Map statistics require processed match data, which has not been generated for this dataset."
          />
        </Card>
      </div>
    </div>
  );
}
