import type { Metadata } from "next";
import Link from "next/link";
import { MarketingShell } from "@/components/landing/marketing-shell";
import { ModuleList } from "@/components/landing/module-list";

export const metadata: Metadata = { title: "Platform | STRATOS" };

export default function PlatformPage() {
  return (
    <MarketingShell>
      <section className="platform-section public-page">
        <div className="platform-intro">
          <h1>Three ways to study competition</h1>
          <p>Meta intelligence has a sample to explore today. Team and player views are planned and have no records yet.</p>
        </div>
        <ModuleList />
        <p className="public-next"><Link href="/overview" className="primary-cta">Enter platform</Link></p>
      </section>
    </MarketingShell>
  );
}
