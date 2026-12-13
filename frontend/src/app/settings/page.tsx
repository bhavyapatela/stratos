import { Settings as SettingsIcon } from "lucide-react";
import { PageHeader } from "@/components/layout/page-header";
import { Card } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";

export default function SettingsPage() {
  return (
    <div>
      <PageHeader title="Settings" subtitle="Application preferences and configuration" />
      <Card>
        <EmptyState
          icon={SettingsIcon}
          title="No settings available yet"
          description="Application configuration will be added as backend integration progresses."
        />
      </Card>
    </div>
  );
}
