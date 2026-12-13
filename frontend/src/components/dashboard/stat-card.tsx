import type { LucideIcon } from "lucide-react";
import { Card } from "@/components/ui/card";

export function StatCard({
  icon: Icon,
  label,
  value,
  caption,
}: {
  icon: LucideIcon;
  label: string;
  value: string;
  caption?: string;
}) {
  return (
    <Card className="flex h-full flex-col justify-between px-5 py-4">
      <div className="flex items-center justify-between">
        <span className="text-[11px] font-medium uppercase tracking-wider text-muted-foreground">
          {label}
        </span>
        <div className="flex h-6 w-6 items-center justify-center rounded bg-accent-muted text-accent">
          <Icon className="h-3.5 w-3.5" strokeWidth={2} />
        </div>
      </div>
      <div>
        <p className="mt-3 text-2xl font-semibold tracking-tight text-foreground">
          {value}
        </p>
        {caption && (
          <p className="mt-1.5 text-[11px] leading-relaxed text-muted-foreground">
            {caption}
          </p>
        )}
      </div>
    </Card>
  );
}
