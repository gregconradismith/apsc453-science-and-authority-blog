# Adding Connections

**Resources → Connections** is the index for new readings and other material that connects to this course. Keep the existing course theme and navigation.

## Add an entry

1. Read and verify the original material. Confirm its author, title, publication date, and direct source URL.
2. Write an HTML fragment in `content/connections/`. Use headings for **Central argument**, **Where this fits in the course**, and **Discussion question**. Put the course-fit section inside `<section id="course-fit">` and link to at least one existing course page using `@@BASE@@` URLs. Every link inside this section must be local to this course; put external reading/source links before or after the section. Distinguish the author's claims from editorial interpretation.
3. Add a record to `content/connections/index.json`, following the existing entry. `date` is the date the note is added; `published` is the original material's publication date. `source` is the fragment filename in the same directory. Use a unique lowercase hyphenated `slug`, a short note `title` and index `summary`, plus `author`, `publication`, `source_title`, and `source_url`.
4. Review the fragment, metadata, and Git diff before publishing. Follow [PUBLISHING.md](PUBLISHING.md): commit and push approved source to `main`, then let GitHub Actions run the build and `scripts/check_site.py` before deployment. Do not build locally or publish manually to `gh-pages`. The build generates `/connections/`, each note, navigation, and search entries; a Connections note needs no second record in `content/manifest.json`.
5. Wait for the Actions build and deployment jobs to succeed, then verify the live Connections index, new note, and search entry. Check the index and note on desktop and mobile.

The original essay stays at its source link. Summaries should be concise and respect source quotation and summarization limits. Reading PDFs and protected course material belong in the private companion.

## Weekly recommendations

Use the Saturday Science & Authority recommendation as a starting point. Each new note should explain where the material fits in the course and include one open-ended discussion question. Keep an accurate source citation and check existing Connections entries to avoid repeats. Publication remains a distinct step after reviewing the prepared note.
