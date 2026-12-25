import { Inter, Space_Grotesk } from "next/font/google";

const body = Inter({ subsets: ["latin"], variable: "--font-body" });
const display = Space_Grotesk({ subsets: ["latin"], variable: "--font-display" });

export const siteFonts = `${body.variable} ${display.variable}`;
