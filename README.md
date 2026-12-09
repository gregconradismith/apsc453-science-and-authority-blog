# APSC 453 Science & Authority

[Open the public course site](https://gregconradismith.github.io/apsc453-science-and-authority-blog/).

This GitHub Pages course site carries forward the public content and original Hemingway Rewritten theme, header artwork, typography, navigation, and page layouts from the former [WordPress course blog](https://scienceauthority.wordpress.com/). WordPress now displays a moved-site notice with links here. Local search works without a WordPress account. Protected course readings and audio are linked through the private companion; some media still rely on their original hosts.

The public [readings bibliography](https://gregconradismith.github.io/apsc453-science-and-authority-blog/readings/) lists citations with DOI links where available and PDF links directly to the [private companion](https://github.com/gregconradismith/apsc453-science-and-authority-private). PDFs and audio require existing GitHub access to that repository. Neither source nor published history includes WordPress exports, passwords, roster pages or reading files. The earlier repos remain archived.

## Repository roles

| Repository | Role |
| --- | --- |
| [Public blog](https://github.com/gregconradismith/apsc453-science-and-authority-blog) | Course website and source |
| [Private course resources](https://github.com/gregconradismith/apsc453-science-and-authority-private) | Protected readings, shared historical handouts, and audio |
| [Private instructor materials](https://github.com/gregconradismith/apsc453-science-and-authority-instructor) | Instructor Notes, activities, reviews, and handoff files |

Instructor Notes links lead to the instructor repository and require its existing GitHub authorization. The reading bibliography continues to link to the separate course-resource repository.

## Edit and deploy

Edit the HTML source in `content/`, theme assets in `theme/`, and route/title inventory in `content/manifest.json`. The build uses relative links for local previews and GitHub Pages. The GitHub Actions workflow builds the site and runs `scripts/check_site.py` on every pull request and push to `main`; pushes to `main` deploy the checked artifact to GitHub Pages. The artifact includes `.nojekyll`.

See [publishing instructions](PUBLISHING.md) and [migration notes](migration-report.json).

## Connections

[Resources → Connections](https://gregconradismith.github.io/apsc453-science-and-authority-blog/connections/) collects new readings and other material, with a separate note explaining each item's argument and where it fits in the course. Add notes in `content/connections/` and register their metadata in `content/connections/index.json`; the builder updates the index, navigation, and search. See [CONNECTIONS.md](CONNECTIONS.md).

## Reviewed legacy links

`content/legacy-link-aliases.json` records verified replacements applied during the build. Historical sources remain recoverable in Git history and the private archive. Protected reading and media links use the private companion with existing GitHub access; external citations retain their source destinations. The published footer links to the current academic website; obsolete WordPress subscription promotions are not used.

## Calendar

Only the [Spring 2026 calendar](https://gregconradismith.github.io/apsc453-science-and-authority-blog/spring-2026-calendar/) is published. At Greg’s request on December 5, 2026, the Fall 2023, Fall 2024, and Fall 2025 calendars were removed from the content and search inventories. `content/calendar-policy.json` records unindexed redirects from those old bookmarks to the latest calendar. Older sources remain recoverable in Git history.

## Announcements

Only the current course-availability announcement is published: last taught Spring 2026, with no next offering before Spring 2028 at the earliest. `content/post-policy.json` records retired posts and archives and preserves the course-page inventory. The announcement index and sidebar listings are built from the active post. Historical post and archive sources remain recoverable in Git history.

## Retired pages

At Greg’s request on December 6, 2026, the obsolete Fall 2024 “Syllabus Test” page was removed from the content and search inventories. Its old URL redirects to the current syllabus. [The page retirement policy](content/page-policy.json) records this exception to the original course-page inventory; the old source is recoverable in Git history.

The Secondhand Smoke backup was consolidated on December 6, 2026. Its additional preparation instructions now appear in the main lesson’s assignment list; the old backup URL redirects there and is excluded from search. All readings, quotations and media are retained.

The computational neuroscience bibliography belongs only to CN. At Greg’s request on December 6, 2026, its duplicate SA source, search entry, and Resources link are removed without any redirect. Other links into the CN website and private reading index are also removed; SA reading guidance uses its own Readings page. The page retirement policy records removals separately from redirects.

SA’s menu and landing page are named Gallery. Both legacy Projects URLs redirect to `/gallery/` within SA. The Gallery retains the existing links to project guides from past offerings.

The Antivaccination lesson is consolidated at its base URL, retaining all discussion readings. The old second-page address redirects there within SA. Four empty drafts (both Scraps pages, Content, and Questions) are retired and redirect to this course’s homepage; they are excluded from search.

On December 6, 2026 Greg requested deletion of both Grading Scheme pages and the syllabus sentence linking to them. The pages are removed without redirects. Merchants of Doubt is consolidated at its base URL, with its original film text, citations, and media retained; the old film address forwards there within SA.

The empty Panic Virus page and third Selling Sickness page were retired with Greg’s approval on December 6, 2026. Their addresses lead to the existing corresponding SA lessons. The separate Antivaccination discussion and Selling Sickness film-resource pages remain available.
