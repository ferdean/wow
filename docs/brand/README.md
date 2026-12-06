# Logo and app icon

Made by Ferran on 6 Dec 2026. The colours are the display's own: blue `#4FB6E3` is zone 2, the rim `#F4EFE6` is `moon`, the hat and bolt `#1A1326` are `ink`; the icon's background runs from `dusk` to `night`.

| File | What | Used |
|------|------|------|
| `app-icon-1024.png` | App icon, 1024 × 1024, opaque | Source of the Home Screen icon |
| `logo-primary.svg` | Logo in colour | Not yet |
| `logo-mono-white.svg` | Logo in one colour, hat and bolt cut out | Source of `display/src/ui/Logo.svelte` |

## Where the app shows them

- **Start screen:** `Logo.svelte` draws the one-colour logo inline in `currentColor`, so it takes the page's `moon` like the title under it. Its height is `min(168px, 24dvh)`, so it fits from 375 × 600 pt with both rider buttons. It is hidden from screen readers: the title next to it names the app. Ride screens stay without it (3C, Direction: nothing but the band is loud).
- **Home Screen icon:** `display/src/assets/apple-touch-icon.png`, 180 × 180, linked from `display/index.html` with `<link rel="apple-touch-icon">`. Vite builds it into `/assets/` with a hash in its name, so the server's existing `/assets` route serves it with the year-long cache; the server is unchanged. iOS takes the icon when the page is added to the Home Screen, so an icon added before this change stays as it was until it is removed and added again.

Regenerate the 180 px icon after changing the 1024 px one, from the repository root:

```
uv run --with pillow python -c "from PIL import Image; Image.open('docs/brand/app-icon-1024.png').convert('RGB').resize((180, 180), Image.Resampling.LANCZOS).save('display/src/assets/apple-touch-icon.png', optimize=True)"
```

## Before merging into main

Made on `feature/garmin-upload`, outside the approved phase documents. 3C needs a revision first: the Start screen with the logo; the Safari rules' row on Add to Home Screen, now with the icon and with iOS 26 opening every Home Screen page as a web app by default (Safari's bars hidden, A-59 then in use); Figure 8 regenerated.

## Sources

- Apple, Safari Web Content Guide, Configuring Web Applications (`apple-touch-icon`, 180 × 180 for iPhone; the title under the icon comes from `<title>` unless `apple-mobile-web-app-title` is set): https://developer.apple.com/library/archive/documentation/AppleApplications/Reference/SafariWebContent/ConfiguringWebApplications/ConfiguringWebApplications.html
- Vite, Features, HTML (`<link href>` assets are processed and bundled): https://vite.dev/guide/features
- WebKit, Safari 26.0 features, every site can be a web app on iOS and iPadOS: https://webkit.org/blog/17333/webkit-features-in-safari-26-0/#every-site-can-be-a-web-app-on-ios-and-ipados
