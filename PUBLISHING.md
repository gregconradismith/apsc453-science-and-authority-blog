# Deploying updates

The editable files are on `main`; GitHub Pages serves the root of `gh-pages`.

1. Commit your source changes on `main`.
2. Run the build and check commands in the README. Preview important pages, both desktop and mobile.
3. Put the generated `dist/` contents at the root of a separate `gh-pages` worktree and commit and push that branch. Keep the `.nojekyll` file. Retain only generated public files in that branch.
4. Verify the GitHub Pages deployment and test the site. Don't copy raw WordPress data or course resource files into either branch.
