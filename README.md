# GarrettNuddPhotography.com

A static site hosted free on GitHub Pages. The website itself is the `docs/` folder. `build.py` generates the pages in it.

## Set your contact email and rebuild

```bash
CONTACT_EMAIL="you@example.com" python3 build.py
```

This puts your address in the footer, on the Contact page and in the inquiry form. Commit and push afterward, and GitHub republishes the site within a minute or two.

## Hosting on GitHub Pages

- Repository settings: **Settings → Pages → Build and deployment → Deploy from a branch → `main` / `/docs`**.
- Custom domain: `www.garrettnuddphotography.com`, set in the `docs/CNAME` file. Tick **Enforce HTTPS** once it's available.
- Each website gets its own repository under the same GitHub account, and each can have its own custom domain.

### DNS at your domain registrar

| Type  | Host  | Value |
|-------|-------|-------|
| A     | @     | 185.199.108.153 |
| A     | @     | 185.199.109.153 |
| A     | @     | 185.199.110.153 |
| A     | @     | 185.199.111.153 |
| CNAME | www   | `<your-github-username>.github.io` |

DNS changes usually take effect within an hour, and can take up to 24 hours. GitHub issues the HTTPS certificate automatically once they do.

## The inquiry form

GitHub Pages can't receive form submissions. When a visitor sends the form, their email app opens with all their answers filled in, addressed to you. To get submissions straight to your inbox without that step, create a free form at a form service such as Formspree, then ask Claude to point the form at it.

## After launch

- Submit `https://www.garrettnuddphotography.com/sitemap.xml` in Google Search Console.
- Set up a Google Business Profile for "Garrett Nudd Photography".
- Link the new site from your Instagram bio and from garrettnudd.com.

## Editing

- Page text lives in `build.py`. Edit it and run the build command again.
- To change a gallery, add or remove matching files in `docs/images/<gallery>/full/` (2500px) and `docs/images/<gallery>/thumb/` (1000px), then rebuild.
- Homepage slideshow photos are listed in `HERO` in `build.py`.
