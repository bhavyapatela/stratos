import Link from "next/link";
import { ArrowRight, type LucideIcon } from "lucide-react";
import { Card } from "@/components/ui/card";

export function ModuleCard({
  icon: Icon,
  title,
  description,
  href,
}: {
  icon: LucideIcon;
  title: string;
  description: string;
  href: string;
}) {
  return (
    <Link href={href} className="group block">
      <Card className="h-full px-5 py-4 transition-colors group-hover:bg-surface-hover">
        <div className="flex items-start justify-between">
          <div className="flex h-8 w-8 items-center justify-center rounded-md bg-accent-muted text-accent">
            <Icon className="h-4 w-4" strokeWidth={2} />
          </div>
          <ArrowRight className="h-3.5 w-3.5 text-muted-foreground transition-transform group-hover:translate-x-0.5 group-hover:text-foreground" />
        </div>
        <p className="mt-3 text-sm font-medium text-foreground">{title}</p>
        <p className="mt-1 text-xs leading-relaxed text-muted-foreground">
          {description}
        </p>
      </Card>
    </Link>
  );
}
