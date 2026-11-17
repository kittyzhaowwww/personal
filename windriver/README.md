# Wind River competitive marketing dashboard

A standalone dashboard for Wind River Chimes, published with GitHub Pages.

| File | What it is |
| --- | --- |
| `index.html` | The dashboard page (React, Tailwind, Lucide from CDNs; no build step). Includes a built-in copy of the data as a fallback. |
| `data.json` | Every number and row on the dashboard. Edit this to change what viewers see. |
| `refresh/requests.json` | The Semrush requests the monthly SEO & GEO refresh runs. |
| `refresh/csv/` | The raw Semrush results from the latest refresh. |
| `refresh/build_data.py` | Turns those results into `data.json` and refreshes the fallback copy inside `index.html`. |
| `refresh/template.html` | The page without data; `build_data.py` fills it in to make `index.html`. |

## How it updates

A Claude scheduled task runs on the 1st of every month. It re-runs the Semrush requests, saves the results in `refresh/csv/`, runs `python3 windriver/refresh/build_data.py`, and commits the new `data.json` and `index.html`. GitHub Pages republishes within a minute or two.

Updated monthly: the **SEO & GEO** tab (Semrush search and AI Search Visibility data). Other tabs are research snapshots, updated on request.
Not updated automatically: the Oct 21, 2026 research snapshot (reviews, news, content, pricing, source vetting), because it is checked by hand against its sources.

## Editing by hand

Edit `data.json` on GitHub (pencil icon) and commit. Each section has a `saved_on` date that appears in the page header. After a manual edit, `index.html`'s built-in fallback copy is older than `data.json` until the next monthly refresh; that's fine, since the page always prefers `data.json`.

## Passcode

The default passcode is `WindRiver2026`. To change it, put the SHA-256 of the new passcode in `PASSCODE_SHA256` near the top of the script in **both** `refresh/template.html` and `index.html`:

```
printf 'NewPasscode' | shasum -a 256
```

The passcode screen keeps casual visitors out. It is not real access control: the page and `data.json` are public files.
