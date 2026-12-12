import type { Metadata } from "next";
import "./globals.css";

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
    <html lang="en">
      <body className="antialiased bg-zinc-950 text-zinc-50">{children}</body>
    </html>
  );
}
