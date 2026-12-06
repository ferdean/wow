# Logo and app icon

Made by Ferran on 6 Dec 2026. The colours are the display's own: blue `#4FB6E3` is zone 2, the rim `#F4EFE6` is `moon`, the hat and bolt `#1A1326` are `ink`; the icon's background runs from `dusk` to `night`.

| File | What | Used |
|------|------|------|
| `app-icon-1024.png` | App icon, 1024 × 1024, opaque | Source of the Home Screen icon |
| `logo-primary.svg` | Logo in colour | Not yet |
| `logo-mono-white.svg` | Logo in one colour, hat and bolt cut out | Source of `display/src/ui/Logo.svelte` |

## Where the app shows them

- **Start screen:** `Logo.svelte` draws the one-colour logo inline in `currentColor`, so it takes the page's `moon` like the title under it. Its height is `min(168px, 24dvh)`, so it fits from 375 × 600 pt with both rider buttons. It is hidden from screen readers: the title next to it names the app. Ride screens stay without it (3C, Direction: nothing but the band is loud).
- **Home Screen icon:** `display/public/apple-touch-icon.png`, 180 × 180, opaque. Vite copies it unchanged to the root of the built display, and `display/index.html` links it with `<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=2">`. Raise `v` whenever the icon changes: the server ignores the query, but a phone sees a new address and fetches the icon again. The server answers `/apple-touch-icon.png` and `/apple-touch-icon-precomposed.png` with it (`no-cache`, so a new icon reaches the phone), or 404 when the display has none. iOS takes the icon when the page is added to the Home Screen, so an icon added before stays as it was until it is removed and added again.
- **Why at the root (6 Dec 2026):** with the icon only under `/assets/` (hashed name), Safari's share sheet showed it, but iOS 26's Add to Home Screen sheet showed a letter "W". Others saw the same on iOS 26 and fixed it by serving the icon at the root paths iOS probes (assumption B-1). With that, Ferran's girlfriend's iPhone showed the shield, but Ferran's, which had tried before, still showed the letter, with no Website Data left for `wow.local`, after a restart and after an iOS update; hence `?v=2` (assumption B-2).

Regenerate the 180 px icon after changing the 1024 px one, from the repository root:

```
uv run --with pillow python -c "from PIL import Image; Image.open('docs/brand/app-icon-1024.png').convert('RGB').resize((180, 180), Image.Resampling.LANCZOS).save('display/public/apple-touch-icon.png', optimize=True)"
```

## Before merging into main

Made on `feature/garmin-upload`, outside the approved phase documents. Before merging:

- 3C revision: the Start screen with the logo; the Safari rules' row on Add to Home Screen, now with the icon and with iOS 26 opening every Home Screen page as a web app by default (Safari's bars hidden, A-59 then in use); Figure 8 regenerated.
- ICD IF-07: the HTTPS site's two icon paths.
- S-ICN-01 (`tests/web/test_server.py`) mapped to a catalogue ID.

## Assumptions

| ID | Assumption | Source | Check |
|---|---|---|---|
| B-1 | iOS 26's Add to Home Screen takes the icon from the site root (`/apple-touch-icon.png` or the precomposed name) when the linked one isn't used, and shows a letter when neither answers with a PNG | Two projects' fixes for the same symptom: github.com/thats-it-dev/pi-web/pull/6, github.com/nuotsu/mlb/pull/76; not in Apple's documentation | Add to Home Screen on the iPhone shows the shield after this change |
| B-2 | iOS remembers a failed icon fetch per address outside Safari's Website Data, so a new address (`?v=2`) makes it fetch again | github.com/nuotsu/mlb/pull/76 (same symptom, fixed by versioning the icon URLs); not in Apple's documentation | Ferran's iPhone shows the shield after this change |

## Sources

- Apple, Safari Web Content Guide, Configuring Web Applications (`apple-touch-icon`, 180 × 180 for iPhone; the title under the icon comes from `<title>` unless `apple-mobile-web-app-title` is set): https://developer.apple.com/library/archive/documentation/AppleApplications/Reference/SafariWebContent/ConfiguringWebApplications/ConfiguringWebApplications.html
- Vite, Features, HTML (`<link href>` assets are processed and bundled): https://vite.dev/guide/features
- WebKit, Safari 26.0 features, every site can be a web app on iOS and iPadOS: https://webkit.org/blog/17333/webkit-features-in-safari-26-0/#every-site-can-be-a-web-app-on-ios-and-ipados
