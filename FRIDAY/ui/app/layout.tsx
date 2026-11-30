import type { Metadata, Viewport } from "next";
import { JetBrains_Mono, Manrope, Space_Grotesk } from "next/font/google";
import "./globals.css";
import "./ultron.css";

/* TASK-WEB-002 (2026-11-15) — the Halo console's type system.
   Space Grotesk is the voice of the room (wordmark, headings,
   commands); Manrope carries conversation and prose; JetBrains
   Mono is kept for numbers and machine readouts only.
   TASK-WEB-003 (2026-11-17) — the ULTRON theme loads its own
   stylesheet after Halo's. TASK-P18-04 (2026-11-30) scoped the
   Halo conversation rules in globals.css to the Halo root
   (.stage), so Halo renders as before at /halo and nothing
   Halo-shaped can leak into the ULTRON stage. The ULTRON stage
   sets its own families in ultron.css and does not depend on
   these variables. */
const grotesk = Space_Grotesk({
  subsets: ["latin"],
  weight: ["500", "600", "700"],
  variable: "--font-grotesk",
  display: "swap",
});

const manrope = Manrope({
  subsets: ["latin"],
  variable: "--font-manrope",
  display: "swap",
});

const jetbrains = JetBrains_Mono({
  subsets: ["latin"],
  weight: ["400", "500", "600"],
  variable: "--font-jetbrains",
  display: "swap",
});

export const metadata: Metadata = {
  title: "FRIDAY",
  description: "One room, one voice, one conversation — and ten specialists listening behind the light.",
  applicationName: "FRIDAY",
};

export const viewport: Viewport = {
  themeColor: "#030409",
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body className={`${grotesk.variable} ${manrope.variable} ${jetbrains.variable}`}>{children}</body>
    </html>
  );
}
