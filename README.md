# USINÉE — Post generator / GitHub Pages

The original generator with dynamic Tumblr Featured Tags. The standalone Featured post checkbox still generates `featured`; the Curation heading and manual post-tags field have been removed.

## Visual system

The interface shares the Tumblr theme’s Lausanne 500/700/750 font URLs, palette, fixed glass header (8px blur), spacing, rounded controls and typography. Styling is embedded in `index.html`, so the existing deployment workflow does not require changes. If updating an existing repository to this release, replace `index.html` and `.github/workflows/sync-and-deploy.yml`, and add `icons/` and `scripts/add_page_metadata.py`. The Featured Tags scraper remains unchanged. Hosted fonts require a connection to Tumblr’s asset host, with Helvetica Neue/Arial as a fallback.

## Publish

1. Create a public GitHub repository (e.g. `usinee-post-generator`).
2. Extract this ZIP and upload its contents to the repository root, including the hidden `.github/workflows/sync-and-deploy.yml` directory. With GitHub's web editor, you can create that file by entering its full path; GitHub Desktop or git can also upload all files together.
3. In repository Settings → Pages, set Build and deployment → Source to **GitHub Actions** (not Deploy from a branch).
4. Open Actions → Sync Tumblr tags and deploy generator → Run workflow, using your default branch. If needed enable Actions first.
5. Open the published URL shown under Settings → Pages or in the workflow deployment.

No API keys, proxy, custom Tumblr changes or server configuration required. GitHub Pages hosts `index.html`, the icons and generated `featured-tags.json`.

## Automatic synchronization

The workflow runs on pushes to the default branch, manually, and every six hours (17 minutes past the hour, UTC). It reads the existing public `#tumblr-featured-tags .featured-tag-token` markup at https://usinee.tumblr.com/. It preserves tag order and original spelling and removes duplicates/reserved administrative tags. The scraper uses Python's standard library; it does not execute JavaScript or use a logged-in session.

The browser reads the generated JSON from the same GitHub Pages origin. If Tumblr is unreachable, the expected markup is missing, the list is empty, or the browser cannot load the JSON, the category section stays hidden. The rest of the form (including the homepage Featured checkbox) works normally. A failed scrape deploys an empty unavailable JSON rather than showing stale categories. The next successful deployment restores them. If GitHub's deployment itself fails, the previously deployed site remains in place.

The checked category tags are appended to the same comma-separated output. Clear form unchecks them. The generator still works as a local HTML file, without the dynamically fetched categories if the browser blocks local fetches. No manual category entry is included.

The starter JSON intentionally has no tags; the first successful GitHub Actions run populates it in the deployed artifact, not in the repository itself. The workflow does not commit changes. To sync immediately, select Run workflow in Actions. GitHub may delay scheduled workflows or disable them after 60 days of repository inactivity on public repositories; you can re-enable them in Actions.

## Local checks

`python3 scripts/fetch_tags.py --html saved-blog.html --output featured-tags.json` tests a saved HTML response. Serve the directory using `python3 -m http.server 8000` to preview the generator with that JSON. The live scrape can be run by omitting `--html`.

## Compact output sidebar

The output panel no longer has its own scrollbar. Short desktop viewports get compact output spacing and an internally scrollable tag preview. If the full panel cannot fit below the header (including long validation messages or manually resized output text), sticky positioning is temporarily disabled so all controls remain reachable through normal page scrolling. The mobile layout remains in normal document flow.

## Browser icons and page metadata

The supplied 512px icon has been saved as a genuine PNG and resized for browser tabs and Apple home-screen bookmarks. The document title is **Metadata Generator for USINÉE**. The HTML includes a page description, application name, author, theme color, Open Graph and X sharing metadata, and a preconnect hint for the existing font host.

The workflow copies the `icons/` directory into the deployment and uses the official GitHub Pages base URL to add canonical and absolute sharing URLs to the generated HTML. No repository owner or domain needs to be entered manually. If the base URL is unavailable, those optional URL-dependent tags are omitted. No indexing restriction or PWA service worker has been added.

For an existing repository, commit the updated HTML, icons directory, new Python metadata script and updated workflow together. A push triggers the existing deployment process.
