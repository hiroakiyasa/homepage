# Buddy Health pages

These pages describe the upcoming Buddy Health app. The store corpus contains all 50 current App Store locales. The app interface remains Japanese; Mochi conversations support Japanese, English, Chinese and Korean.

## Rebuild

Run `python3 buddy-health/build.py` from this repository. It uses the committed files under `buddy-health/content/locales/`, the reviewed icon and the four-language `legal-content.json`; it requires no Mac-only path.

After the app's reviewed copy changes, explicitly sync it with:

```sh
python3 buddy-health/build.py --app-root /absolute/path/to/health-app-buddy-release
```

The source-manifest records the exact localization-file hashes. Standard `scripts/brand/build.py` invokes this generator after its own generated pages, so the discovery links and llms section survive regeneration. The generator also applies the existing site counter and official-social-link components.

## Screenshots and availability

Files `assets/01-home.webp` through `assets/08-privacy.webp` must be actual app captures using fictional sample records. If they are absent the hero shows the real app icon and omits the screenshot section. Generated decorative artwork must not fabricate app features.

Keep the localized coming-soon notice until the corresponding public store release has been observed. Add download destinations only after the actual app page is available.

## Verification

The standard static, SEO, content-consistency, visitor-counter and social-navigation gates apply. The hreflang regression check also covers an x-default language selector and rejects missing return links. Metadata and schema contain no invented ratings, review counts, prices or release status.
