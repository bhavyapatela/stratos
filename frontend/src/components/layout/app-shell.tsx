"use client";

import type { ReactNode } from "react";
import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Sidebar } from "@/components/layout/sidebar";

const WORKSPACE_LINKS = [
  ["Overview", "/overview"],
  ["Meta", "/meta-intelligence"],
  ["Teams", "/team-intelligence"],
  ["Players", "/player-intelligence"],
  ["Research", "/research"],
  ["Settings", "/settings"],
] as const;

const PUBLIC_ROUTES = ["/", "/platform", "/analytics", "/about"];

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  if (PUBLIC_ROUTES.includes(pathname)) return <>{children}</>;
  const isOverview = pathname === "/overview";
  return (
    <div className={`min-h-screen bg-background${isOverview ? "" : " intelligence-shell"}`}>
      <Sidebar />
      <div className="flex min-h-screen min-w-0 flex-col md:pl-60">
        {!isOverview && <header className="intelligence-mobile-nav">
          <Link href="/" className="intelligence-mobile-brand"><Image src="/brand/stratos-logo.png" alt="STRATOS" width={27} height={27} /><span>STRATOS</span></Link>
          <nav aria-label="Intelligence sections">{WORKSPACE_LINKS.map(([label, href]) => <Link key={href} href={href} aria-current={pathname === href ? "page" : undefined}>{label}</Link>)}</nav>
        </header>}
        <main className="flex-1 px-6 py-8 md:px-10">{children}</main>
      </div>
    </div>
  );
}
