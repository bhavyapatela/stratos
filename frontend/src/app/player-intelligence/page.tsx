import { UserRound, Swords } from "lucide-react";
import { PageHeader } from "@/components/layout/page-header";
import { Card, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";

export default function PlayerIntelligencePage() {
  return (
    <div>
      <PageHeader
        title="Player Intelligence"
        subtitle="Player participation and agent usage across accessible series"
      />

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <div>
              <CardTitle>Player Participation</CardTitle>
              <CardDescription>Series appearances and roster activity</CardDescription>
            </div>
            <UserRound className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <EmptyState
            icon={UserRound}
            title="No processed data available yet"
            description="Player participation analytics require processed match data, which has not been generated for this dataset."
          />
        </Card>

        <Card>
          <CardHeader>
            <div>
              <CardTitle>Agent Usage</CardTitle>
              <CardDescription>Per-player agent pick distribution</CardDescription>
            </div>
            <Swords className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <EmptyState
            icon={Swords}
            title="No processed data available yet"
            description="Agent usage analytics require processed match data, which has not been generated for this dataset."
          />
        </Card>
      </div>
    </div>
  );
}
