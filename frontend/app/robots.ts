import type { MetadataRoute } from "next"

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [
      {
        userAgent: "*",
        allow: ["/"],
        disallow: ["/api/", "/node_modules/"],
      },
      { userAgent: "GPTBot", allow: ["/"] },
      { userAgent: "ChatGPT-User", allow: ["/"] },
      { userAgent: "PerplexityBot", allow: ["/"] },
      { userAgent: "ClaudeBot", allow: ["/"] },
    ],
    sitemap: "https://your-domain.com/sitemap.xml",
  }
}


