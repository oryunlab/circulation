# Air Kuala live levels (Cloudflare Worker)

JPS Public InfoBanjir sends no CORS header, so the Air Kuala page can't read it from the
visitor's browser. GitHub's scheduled refresh of `levels.json` runs only every 5–7 hours in
practice. This Worker reads the JPS table on request, keeps the three confluence stations, and
returns the same JSON as `levels.json` with CORS, cached for 10 minutes. Free plan is enough.

## Deploy (once, about 5 minutes)

    cd tools/air-kuala/worker
    npx wrangler login        # the Cloudflare account that holds circulatorysensing.com
    npx wrangler deploy       # prints https://air-kuala-levels.<your-subdomain>.workers.dev

Check it: open that URL; it should show the three stations with a recent `updated` time.

Then put the URL in `public/air-kuala/index.html` (`const LIVE_URL = ... || '<url>'`), push to
main, and the page reads it first. Without it (or if the Worker fails) the page falls back to
`levels.json`, then to the saved levels in the page. Test before setting it with
`/air-kuala/?live=<url>`.
