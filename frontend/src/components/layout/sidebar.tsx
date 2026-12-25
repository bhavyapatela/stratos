"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Swords,
  Users,
  UserRound,
  Database,
  Settings,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { NAV_ITEMS } from "@/lib/constants";

const ICONS = {
  "/": LayoutDashboard,
  "/meta-intelligence": Swords,
  "/team-intelligence": Users,
  "/player-intelligence": UserRound,
  "/research": Database,
  "/settings": Settings,
} as const;

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed inset-y-0 left-0 z-40 hidden w-60 shrink-0 flex-col border-r border-border bg-background md:flex">
      <div className="flex h-16 shrink-0 items-center gap-2.5 border-b border-border px-5">
        <Image
          src="/brand/stratos-logo.png"
          alt="STRATOS"
          width={28}
          height={28}
          className="h-7 w-7 shrink-0"
          priority
        />
        <span className="text-[15px] font-semibold tracking-wide text-foreground">
          STRATOS
        </span>
      </div>

      <nav className="flex-1 space-y-0.5 overflow-y-auto px-3 py-4">
        {NAV_ITEMS.map((item) => {
          const Icon = ICONS[item.href];
          const href = item.href === "/" ? "/overview" : item.href;
          const active =
            item.href === "/" ? pathname === "/overview" : pathname.startsWith(item.href);

          return (
            <Link
              key={item.href}
              href={href}
              className={cn(
                "relative flex items-center gap-2.5 rounded-md px-3 py-2 text-[13px] font-medium transition-colors",
                active
                  ? "bg-surface text-foreground"
                  : "text-muted-foreground hover:bg-surface/60 hover:text-foreground"
              )}
            >
              {active && (
                <span className="absolute left-0 top-1/2 h-4 w-0.5 -translate-y-1/2 rounded-full bg-accent" />
              )}
              <Icon
                className={cn("h-4 w-4 shrink-0", active && "text-accent")}
                strokeWidth={2}
              />
              <span className="truncate">{item.label}</span>
            </Link>
          );
        })}
      </nav>

      <div className="shrink-0 border-t border-border px-5 py-4">
        <p className="text-[11px] leading-relaxed text-muted-foreground">
          Research prototype. Dataset figures reflect discovery results.
        </p>
      </div>
    </aside>
  );
}
