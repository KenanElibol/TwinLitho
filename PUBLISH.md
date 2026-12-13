# Publish the TwinLitho website

1. Extract this ZIP. Open https://github.com/KenanElibol/TwinLitho in your browser and sign in.
2. In the repository root on the main branch, select Add file > Upload files. Upload `index.html`, `sitemap.xml`, and `twinlitho-social.png`. Replace the existing `index.html` if present. Optionally upload the empty `.nojekyll` file to disable Jekyll processing (if the upload dialog hides it, create it using GitHub's Add file > Create new file). Leave all existing Python, notebook, documentation, build workflow and license files in place. This page embeds the application screenshots and does not depend on other local assets for rendering. `PUBLISH.md` is only an instruction file; no need to upload it.
3. Commit with message `Add TwinLitho project website and search metadata`.
4. Open repository Settings > Pages. In Build and deployment choose Deploy from a branch, select main and /(root), then Save. If an existing Pages deployment uses a different source, changing it to root will replace that website with this page. Confirm that GitHub reports a successful deployment.
5. The expected URL is https://kenanelibol.github.io/TwinLitho/ (assuming the repository owner and name are unchanged). Use the actual URL displayed in Pages settings if it differs; update canonical, social metadata and sitemap accordingly.
6. Add the website URL to the repository About > Website field and link to it from your GitHub profile README and professional pages.

## Google Search Console

Once the site is live, add a URL-prefix property for the website, complete the ownership verification method provided by Google (e.g. upload the verification HTML file to the repository root), submit `sitemap.xml` under Sitemaps, and use URL Inspection to request indexing of the homepage. Google provides the unique verification file; this package does not invent one. Crawling, indexing and ranking are not guaranteed. The sitemap and metadata use the expected GitHub Pages URL.

## Scope and testing

The page documents the native TwinLitho v2.0 desktop source from the supplied release package. It does not contain a simulator, and it does not claim that a Windows EXE is already published. Links use the specified repository and assume its default branch is `main`; remote URLs could not be verified in this environment. The website was checked in Chromium using HTML content at desktop (1440 px) and mobile (390 px) widths, with all screenshots loaded and expandable instructions working. Deployment itself requires the repository owner's GitHub access. No repository files or settings were changed remotely.
