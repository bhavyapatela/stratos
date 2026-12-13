import { Swords, Map } from "lucide-react";
import { PageHeader } from "@/components/layout/page-header";
import { Card, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";

export default function MetaIntelligencePage() {
  return (
    <div>
      <PageHeader
        title="Meta Intelligence"
        subtitle="Agent composition and map trends across accessible series"
      />

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <div>
              <CardTitle>Agent Composition Trends</CardTitle>
              <CardDescription>Pick rates and role distribution over time</CardDescription>
            </div>
            <Swords className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <EmptyState
            icon={Swords}
            title="No processed data available yet"
            description="Agent composition analytics require processed match data, which has not been generated for this dataset."
          />
        </Card>

        <Card>
          <CardHeader>
            <div>
              <CardTitle>Map Trends</CardTitle>
              <CardDescription>Map pick/ban and win-rate patterns</CardDescription>
            </div>
            <Map className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <EmptyState
            icon={Map}
            title="No processed data available yet"
            description="Map trend analytics require processed match data, which has not been generated for this dataset."
          />
        </Card>
      </div>
    </div>
  );
}
