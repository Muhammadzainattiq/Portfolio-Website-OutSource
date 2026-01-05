import type React from "react"
import type { Metadata } from "next"
import { Inter } from "next/font/google"
import "./globals.css"

const inter = Inter({ subsets: ["latin"] })

export const metadata: Metadata = {
  metadataBase: new URL("https://your-domain.com"),
  title: {
    default: "Your Name – Agentic AI Engineer & Freelancer",
    template: "%s | Your Name – Agentic AI Engineer & Freelancer",
  },
  description:
    "Portfolio of an AI Engineer specializing in Agentic AI, AI agents, and freelance AI solutions. Explore projects, skills, and contact information.",
  generator: "v0.dev",
  applicationName: "AI Portfolio",
  keywords: [
    "AI",
    "AI Agents",
    "Agentic AI",
    "AI Engineer",
    "Agentic AI Engineer",
    "Freelancer",
  ],
  authors: [{ name: "Your Name", url: "https://your-domain.com" }],
  alternates: {
    canonical: "/",
  },
  openGraph: {
    type: "website",
    url: "https://your-domain.com/",
    siteName: "Your Name – Agentic AI Engineer & Freelancer",
    title: "Your Name – Agentic AI Engineer & Freelancer",
    description:
      "Portfolio of an AI Engineer specializing in Agentic AI, AI agents, and freelance AI solutions.",
  },
  twitter: {
    card: "summary_large_image",
    title: "Your Name – Agentic AI Engineer & Freelancer",
    description:
      "Portfolio of an AI Engineer specializing in Agentic AI, AI agents, and freelance AI solutions.",
    creator: "@your_handle",
  },
  robots: {
    index: true,
    follow: true,
  },
  viewport: {
    width: "device-width",
    initialScale: 1,
  },
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <link rel="canonical" href="https://your-domain.com/" />
        <script
          type="application/ld+json"
          // eslint-disable-next-line react/no-danger
          dangerouslySetInnerHTML={{
            __html: JSON.stringify({
              "@context": "https://schema.org",
              "@type": "Person",
              name: "Your Name",
              url: "https://your-domain.com/",
              jobTitle: ["AI Engineer", "Agentic AI Engineer", "Freelancer"],
              sameAs: [
                "https://www.linkedin.com/in/your-profile",
                "https://github.com/your-username",
                "https://x.com/your_handle",
                "https://www.youtube.com/@YourChannel",
                "https://leetcode.com/u/your-username/",
                "https://huggingface.co/your-username",
                "https://www.hackerrank.com/profile/your-username",
                "https://www.kaggle.com/your-username",
              ],
              knowsAbout: [
                "AI",
                "AI Agents",
                "Agentic AI",
                "LangChain",
                "LangGraph",
                "FastAPI",
                "Next.js",
              ],
            }),
          }}
        />
      </head>
      <body className={inter.className}>{children}</body>
    </html>
  )
}
