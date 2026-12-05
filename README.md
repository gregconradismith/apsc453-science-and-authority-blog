# APSC 453 Science & Authority

[Open the public course site](https://gregconradismith.github.io/science-and-authority-blog/).

This static GitHub Pages site reproduces the current [WordPress course blog](https://scienceauthority.wordpress.com/) using the original Hemingway Rewritten theme, header artwork, typography, navigation, page layouts and public content. Local search works without a WordPress account. WordPress commenting, subscriptions and authenticated pages remain on WordPress. Some videos and audio still rely on their original hosts.

[Protected readings and audio](https://github.com/gregconradismith/science-and-authority-blog-private) require permission to the private companion. Neither source nor published history includes WordPress exports, passwords, roster pages or protected reading files. The earlier repos remain archived.

## Edit and build

Edit the HTML source in `content/` and theme assets in `theme/`. The route and title inventory is `content/manifest.json`. The build uses relative links for both local previews and GitHub Pages.

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build.py
python3 scripts/check_site.py
python3 -m http.server 8765 --directory dist
```

GitHub Pages serves the generated `gh-pages` branch. See [publishing instructions](PUBLISHING.md) and [migration notes](migration-report.json).
