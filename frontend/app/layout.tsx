import type { Metadata } from "next";
import { IBM_Plex_Mono, IBM_Plex_Sans, IBM_Plex_Serif } from "next/font/google";
import { Header } from "@/components/chrome/Header";
import { Footer } from "@/components/chrome/Footer";
import { SyntheticBanner } from "@/components/primitives/Banner";
import { strings } from "@/lib/i18n/en";
import "@/styles/globals.css";

const plexSerif = IBM_Plex_Serif({
  subsets: ["latin"],
  weight: ["400", "600", "700"],
  variable: "--font-plex-serif",
  display: "swap",
});
const plexSans = IBM_Plex_Sans({
  subsets: ["latin"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-plex-sans",
  display: "swap",
});
const plexMono = IBM_Plex_Mono({
  subsets: ["latin"],
  weight: ["400", "500", "600"],
  variable: "--font-plex-mono",
  display: "swap",
});

export const metadata: Metadata = {
  title: {
    default: strings.meta.title,
    template: "%s · KEO",
  },
  description: strings.meta.description,
  applicationName: strings.meta.siteName,
  metadataBase: new URL("https://knowledge-elasticity.org"),
  openGraph: {
    title: strings.meta.title,
    description: strings.meta.description,
    siteName: strings.meta.siteName,
    type: "website",
  },
  twitter: {
    card: "summary_large_image",
    title: strings.meta.title,
    description: strings.meta.description,
  },
  robots: { index: true, follow: true },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="en"
      className={`${plexSerif.variable} ${plexSans.variable} ${plexMono.variable}`}
    >
      <body>
        <SyntheticBanner />
        <Header updatedAt="April 2026" />
        <main id="content" className="mx-auto max-w-wide px-6 py-10">
          {children}
        </main>
        <Footer />
      </body>
    </html>
  );
}
