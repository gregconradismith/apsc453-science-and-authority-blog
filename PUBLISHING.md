# Publishing updates

The editable source is on `main`. GitHub Actions installs the declared Python dependencies, runs `scripts/build.py`, checks the generated site with `scripts/check_site.py`, and uploads the checked `dist/` artifact to GitHub Pages. The workflow runs validation for pull requests and deploys successful pushes to `main`. It retains the generated `.nojekyll` file.

To publish, commit and push the approved source changes to `main`. Monitor the **Build and deploy course site** workflow until both build and deployment jobs succeed, then verify the live pages and important links. A `workflow_dispatch` run is available for an intentional redeploy. Do not publish by copying files manually to `gh-pages`; that branch is retained as the previous deployment history.

The workflow is defined in `.github/workflows/pages.yml`. It does not copy raw WordPress data, protected readings, or course resource files into the public artifact.
