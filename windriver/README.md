# Wind River competitive marketing dashboard

A standalone dashboard for Wind River Chimes, published with GitHub Pages.

| File | What it is |
| --- | --- |
| `index.html` | The dashboard page (React, Tailwind, Lucide from CDNs; no build step). Includes a built-in copy of the data as a fallback. |
| `data.enc.json` | Every number and row on the dashboard, **encrypted** with the passcode (AES-256-GCM). |
| `refresh/requests.json` | The Semrush requests the monthly SEO & GEO refresh runs. |
| `refresh/build_data.py` | Turns Semrush results and edits into new encrypted `data.enc.json` and `index.html`. |
| `refresh/crypt.py` | Decrypts `data.enc.json` to a local `data.json` for editing, and encrypts it back. |
| `refresh/template.html` | The page without data; `build_data.py` fills it in to make `index.html`. |

## How it updates

A Claude scheduled task runs on the 1st of every month. It re-runs the Semrush requests, saves the results in `refresh/csv/`, runs `python3 windriver/refresh/build_data.py`, and commits the new `data.json` and `index.html`. GitHub Pages republishes within a minute or two.

Updated monthly: the **SEO & GEO** tab (Semrush search and AI Search Visibility data). Other tabs are research snapshots, updated on request.
Not updated automatically: the Oct 21, 2026 research snapshot (reviews, news, content, pricing, source vetting), because it is checked by hand against its sources.

## Editing by hand

Nothing readable is published: `data.json` and the raw Semrush files are git-ignored and never committed.

```
export WR_DASH_PASSCODE='the passcode'
python3 windriver/refresh/crypt.py decrypt        # data.enc.json -> data.json (local)
# edit windriver/data.json
python3 windriver/refresh/build_data.py --embed-only   # re-encrypts data.enc.json and index.html
git add windriver && git commit -m "..." && git push
```

## Passcode and crawlers

The page shows a passcode screen, and the data only exists as ciphertext until the right passcode is entered in the browser, so search engines, scrapers and AI crawlers that fetch the files get nothing readable. The page also asks crawlers not to index or use it (robots meta tag).

To change the passcode: decrypt with the old one, then run `build_data.py --embed-only` with `WR_DASH_PASSCODE` set to the new one, commit, and update the passcode in both Claude scheduled tasks. Anyone with the passcode can read the data, so share it like a password.

Note: commits made before Nov 17, 2026 contain the data unencrypted in this repository's history. Keep the repository private.
