# Tasneef & Radhia: wedding invitation site

Static site for GitHub Pages. No build step needed on GitHub; plain HTML.

| Page | Who gets it | Path |
|---|---|---|
| Wedding only | All wedding guests (~500) | `/` |
| Wedding + reception | Reception guests only (~100) | `/rk7q2t/` |

The reception page sits at an unguessable folder name and is marked `noindex`, so it won't show up in search. Anyone who has its link can still open it, so share it only with reception guests.

## Publish
1. Upload everything in this folder to the repository root (keep the folder structure).
2. Repo → Settings → Pages → Source: *Deploy from a branch* → `main` / `(root)` → Save.
3. Wait 1–2 minutes, then open the site on a phone that is not signed in to anything.

## RSVP → Google Sheet
RSVPs post to a Google Apps Script web app attached to the sheet **Tasneef & Radhia RSVP**.
The script is in `apps-script/Code.gs` (setup steps are at the top of that file).
Until the web-app URL is added to both pages (`SHEET_URL` in each `index.html`), the RSVP button falls back to a pre-filled WhatsApp message to Towsif.

## Link previews
WhatsApp/Facebook previews use absolute URLs in the `og:image` / `og:url` tags, currently set to
`https://tasneefweds.github.io/`. If the site lives at a different address, those tags must be updated.
