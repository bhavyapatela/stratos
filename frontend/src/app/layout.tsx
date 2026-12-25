import type { Metadata } from "next";
import "./globals.css";
import { AppShell } from "@/components/layout/app-shell";
import { siteFonts } from "@/components/landing/fonts";

export const metadata: Metadata = {
  title: "STRATOS | VALORANT Competitive Intelligence",
  description: "VALORANT Competitive Intelligence & Performance Research Engine",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={siteFonts}>
      <body className="antialiased">
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
