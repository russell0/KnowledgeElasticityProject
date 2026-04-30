export function GET() {
  const body = `User-agent: *\nAllow: /\n\nSitemap: https://knowledge-elasticity.org/sitemap.xml\n`;
  return new Response(body, { headers: { "content-type": "text/plain" } });
}
