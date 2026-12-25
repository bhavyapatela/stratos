import { Card, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Database, FileSearch, RadioTower } from "lucide-react";

const ACTIVITY = [
  {
    icon: RadioTower,
    label: "Central Data discovery run completed",
    detail: "7,226 VALORANT series reported by allSeries",
    time: "2026-12-13",
  },
  {
    icon: Database,
    label: "Series State connectivity verified",
    detail: "Confirmed against completed series 562389",
    time: "2026-12-12",
  },
  {
    icon: FileSearch,
    label: "GRID Open Access client added",
    detail: "Ingestion client and discovery report committed",
    time: "2026-12-12",
  },
];

export function ActivityFeed() {
  return (
    <Card className="flex h-full flex-col">
      <CardHeader>
        <div>
          <CardTitle>Recent Data Activity</CardTitle>
          <CardDescription>Latest ingestion and discovery events</CardDescription>
        </div>
      </CardHeader>
      <ul className="divide-y divide-border-subtle">
        {ACTIVITY.map((item) => (
          <li key={item.label} className="flex items-start gap-3 px-5 py-3.5">
            <item.icon className="mt-0.5 h-3.5 w-3.5 shrink-0 text-muted-foreground" strokeWidth={2} />
            <div className="min-w-0 flex-1">
              <p className="text-[13px] font-medium text-foreground">{item.label}</p>
              <p className="mt-0.5 text-xs text-muted-foreground">{item.detail}</p>
            </div>
            <span className="shrink-0 text-[11px] text-muted-foreground">{item.time}</span>
          </li>
        ))}
      </ul>
    </Card>
  );
}
