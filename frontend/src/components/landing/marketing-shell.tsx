"use client";

import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState, type ReactNode } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { useGSAP } from "@gsap/react";
import { Menu, X } from "lucide-react";

gsap.registerPlugin(ScrollTrigger, useGSAP);

const PAGES = [
  ["Platform", "/platform"],
  ["Analytics", "/analytics"],
  ["About", "/about"],
] as const;

const GITHUB = "https://github.com/bhavyapatela/stratos";

export function MarketingShell({ children }: { children: ReactNode }) {
  const ref = useRef<HTMLElement>(null);
  const pathname = usePathname();
  const [menuOpen, setMenuOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const update = () => setScrolled(window.scrollY > 24);
    update();
    window.addEventListener("scroll", update, { passive: true });
    return () => window.removeEventListener("scroll", update);
  }, []);

  useGSAP(
    () => {
      const media = gsap.matchMedia();
      media.add("(prefers-reduced-motion: no-preference)", () => {
        gsap.utils.toArray<HTMLElement>("[data-reveal]").forEach((element) => {
          gsap.from(element, { y: 28, duration: 0.7, ease: "power2.out", scrollTrigger: { trigger: element, start: "top 88%", once: true } });
        });
        if (ref.current?.querySelector(".bar-chart")) {
          gsap.from(".bar-track > span", { scaleX: 0.6, transformOrigin: "left center", stagger: 0.06, duration: 0.9, ease: "power3.out", scrollTrigger: { trigger: ".bar-chart", start: "top 85%", once: true } });
        }
      });
      return () => media.revert();
    },
    { scope: ref },
  );

  return (
    <main className="landing-page" ref={ref} id="top">
      <header className={`site-header${scrolled || menuOpen ? " is-solid" : ""}`}>
        <Link href="/" className="brand-lockup">
          <Image src="/brand/stratos-logo.png" alt="" width={34} height={34} priority />
          <span>STRATOS<small>Competitive intelligence</small></span>
        </Link>
        <nav id="site-nav" className={`site-nav${menuOpen ? " is-open" : ""}`} aria-label="Main">
          {PAGES.map(([label, href]) => (
            <Link key={href} href={href} aria-current={pathname === href ? "page" : undefined} onClick={() => setMenuOpen(false)}>{label}</Link>
          ))}
          <a href={GITHUB} target="_blank" rel="noreferrer">GitHub</a>
        </nav>
        <div className="site-actions">
          <Link href="/overview" className="site-cta">Enter platform</Link>
          <button type="button" className="site-menu" aria-controls="site-nav" aria-expanded={menuOpen} aria-label={menuOpen ? "Close menu" : "Open menu"} onClick={() => setMenuOpen((open) => !open)}>
            {menuOpen ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
      </header>

      {children}

      <footer className="site-footer">
        <div className="site-footer-inner">
          <div className="site-footer-brand">
            <Link href="/"><Image src="/brand/stratos-logo.png" alt="" width={26} height={26} />STRATOS</Link>
            <p>Independent VALORANT competitive intelligence research.</p>
          </div>
          <nav aria-label="App">
            <h2>App</h2>
            <Link href="/overview">Overview</Link>
            <Link href="/meta-intelligence">Meta intelligence</Link>
            <Link href="/team-intelligence">Team intelligence (planned)</Link>
            <Link href="/player-intelligence">Player intelligence (planned)</Link>
          </nav>
          <nav aria-label="Project">
            <h2>Project</h2>
            <Link href="/about">About</Link>
            <Link href="/research">Data sources</Link>
            <a href={GITHUB} target="_blank" rel="noreferrer">GitHub</a>
          </nav>
        </div>
        <p className="site-footer-legal"><span>© 2026 STRATOS</span><span>VALORANT data from GRID Open Access</span></p>
      </footer>
    </main>
  );
}
