# WikiScrapper

A specialized CLI tool designed to scrape documentation wikis, clean up the "noise" (navbars, footers, sidebars), and convert them into high-quality Markdown files suitable for ingestion by Large Language Models (LLMs) or tools like **Repomix**.
then feed that wiki you've scraped to feed into your dumb AI

## Key Features

- **LLM-Optimized Output**: Strips HTML clutter and injects metadata headers (source URL, domain) into every file to reduce hallucinations.
- **Smart Selectors**: Allows targeting specific content areas (e.g., `article`, `main`) to save tokens.
- **JavaScript Rendering**: Optional Playwright integration to scrape SPAs (React, Vue, Docusaurus) that require JS to load content.
- **Resumable**: Automatically saves checkpoints. If the process is interrupted, simply run the command again to resume.
- Polite by default: adds a delay so you don't get IP-banned.
- Respecting robots.txt
- Robust network behavior (retries, timeouts)
- URL normalization & deduplication
- Safe file path generation
- Checkpointing for resume
- Optional JS-render mode using Playwright (opt-in)

## Installation

Requires Python 3.8+.

1. Clone repo:
```bash
git clone https://github.com/liyankova/wikiscrapper.git
cd wikiscrapper
```

2. Set up a virtual environment (trust me, it's good practice):
```bash
# only for macOS/linux with bash and zsh, other than that make sure to browse how to do
python -m venv venv
source venv/bin/activate
pip install -e . # or pip install -r requirement.txt
```

3. (Optional) If you plan to use JS-render mode, install Playwright browsers:
```bash
# install Python package (already in dependencies if using pyproject)
pip install playwright

# install browser binaries (required)
playwright install chromium
```

## Usage Guide

Run the scraper using the module syntax:

```bash
python -m wikiscrapper [URL] [OPTIONS]
```

### 1\. The "Best Practice" (Clean & Efficient)

For most documentation sites, you want to grab only the main content to save tokens and remove navigation links. Use `--selector` to target the content container.

```bash
# Targets <article> or <main> tags. Ideal for Docusaurus, VitePress, etc.
python -m wikiscrapper [https://gsap.com/docs](https://gsap.com/docs) \
  --selector ".documentation-content, article, main" \
  --depth 2 \
  --output ./gsap-wiki
```

### 2\. Scraping Heavy Javascript Sites (SPAs)

If the downloaded files are empty or say "You need to enable JavaScript", enable the `--js` flag. This uses a headless browser to render the page first.

```bash
# Note: Slower than standard mode, but necessary for some sites.
python -m wikiscrapper [https://react.dev/reference/react](https://react.dev/reference/react) \
  --js \
  --selector "article" \
  --output ./react-wiki
```

### 3\. Resuming vs Fresh Start

By default, the scraper resumes from where it left off (using `wikiscrapper-checkpoint.json`).

```bash
# Resume a stopped job (no flag needed)
python -m wikiscrapper "https://example.com" 

# Force a complete restart (deletes old checkpoint)
python -m wikiscrapper "https://example.com" --fresh
```

## Options Reference

| Flag | Short | Description |
| :--- | :--- | :--- |
| `--output` | `-o` | Directory to save files (default: `./llm_docs`) |
| `--depth` | `-d` | Crawl depth (1 = current page + direct links) |
| `--selector`| `-s` | CSS selector for content (e.g., `"article, .main"`) |
| `--js` | `-j` | Enable Playwright JS rendering |
| `--fresh` | `-F` | Ignore checkpoint and start over |
| `--no-robots`| | Ignore `robots.txt` rules (Use responsibly) |
| `--delay` | | Delay between requests in seconds (default: 1.0) |
| `--verbose` | `-v` | Show detailed logs and skipped pages |

## Notes & Limitations
- This tool targets static documentation pages by default. JS-heavy SPA sites may require `--js`.
- Playwright increases dependencies and resource usage; use only when necessary.
- Respect site Terms-of-Service and robots.txt rules.

MIT License
