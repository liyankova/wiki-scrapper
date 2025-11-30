import time
from collections import deque
from urllib.parse import urlparse
from rich.console import Console
from pathlib import Path
import re
import requests
from bs4 import BeautifulSoup

# Import existing utilities
from .fetcher import make_session, fetch
from .robots import RobotsCache
from .utils import normalize_url, is_same_domain, ensure_relative_link, detect_best_selector
# Import updated modules
from .formatter import format_content_for_llm
from .storage import save_checkpoint, load_checkpoint, save_content_with_metadata

console = Console()

def _choose_parser():
    try:
        import lxml
        return "lxml"
    except Exception:
        return "html.parser"

def run_scrape(
    start_url: str,
    output_dir: str,
    selector: str = None,
    max_depth: int = 1,
    user_agent: str = None,
    delay: float = 1.0,
    file_format: str = "md",
    same_host: bool = True,
    max_pages: int = 0,
    checkpoint_path: str = "wikiscrapper-checkpoint.json",
    js_render: bool = False,
    ignore_checkpoint: bool = False,
    quiet: bool = False,
    verbose: bool = False,
    no_robots: bool = False,
):
    session = make_session()
    headers = {"User-Agent": user_agent or "wikiscrapper/0.2 (+https://github.com/liyankova/wiki-scrapper)"}
    robots = RobotsCache()
    parser = _choose_parser()

    start_norm = normalize_url(start_url)
    base_domain = urlparse(start_url).netloc

    visited, queue = (set(), [])
    if not ignore_checkpoint:
        visited, queue = load_checkpoint(checkpoint_path)
        if visited or queue:
            console.print(f"[yellow]Resuming from checkpoint:[/yellow] visited={len(visited)}, queued={len(queue)}")

    if not visited and not queue:
        queue = deque([(start_norm, 0)])
        visited = set()
    else:
        queue = deque(queue)

    pages_saved = 0
    pages_fetched = 0
    skipped = 0

    # Prepare selectors
    if selector:
        selectors = [s.strip() for s in selector.split(",") if s.strip()]
    else:
        selectors = None  # Will auto-detect

    def print_summary(newline=False):
        summary = f"Fetched: {pages_fetched}  Saved: {pages_saved}  Skipped: {skipped}  Queue: {len(queue)}"
        end_char = "\n" if newline else "\r"
        console.print(summary, end=end_char)

    if not quiet:
        print_summary()

    auto_detected_once = False

    while queue:
        current, depth = queue.popleft()
        
        # Skip conditions
        if current in visited:
            continue
        if max_depth is not None and depth > max_depth:
            continue
        if max_pages and pages_saved >= max_pages:
            if verbose: console.print("[yellow]Reached max-pages limit.[/yellow]")
            break

        # Robots check
        if not no_robots:
            if not robots.allowed(headers.get("User-Agent", "*"), current):
                if verbose: console.print(f"[yellow]Skipping (robots): {current}[/yellow]")
                visited.add(current)
                continue

        pages_fetched += 1
        if verbose: console.print(f"[{depth}/{max_depth}] Fetching: {current}")

        # Fetching Logic
        try:
            if js_render:
                # (Simplified for brevity: assuming renderer works as in your original code)
                try:
                    from .renderer import render_page
                    timeout_ms = int(getattr(session, "request_timeout", 10) * 1000)
                    html = render_page(current, timeout=timeout_ms, user_agent=headers.get("User-Agent"))
                    class DummyResp:
                        def __init__(self, content): self.content = content.encode("utf-8")
                        def raise_for_status(self): pass
                    resp = DummyResp(html)
                except Exception as re:
                     console.print(f"[red]JS render failed:[/red] {re} - fallback to requests")
                     resp = fetch(session, current, headers)
            else:
                resp = fetch(session, current, headers)
        except requests.RequestException as e:
            if verbose: console.print(f"[red]Request failed:[/red] {e}")
            visited.add(current)
            continue

        # Parsing
        try:
            soup = BeautifulSoup(resp.content, parser)
        except Exception:
            soup = BeautifulSoup(resp.content, "html.parser")

        # Selector Strategy
        if selectors is None and not auto_detected_once:
            candidates = detect_best_selector(resp.content.decode("utf-8", errors="ignore"))
            selectors = candidates if candidates else ["main", "article", ".content", "#content", "body"]
            auto_detected_once = True
            if verbose: console.print(f"[blue]Auto-detected selectors:[/blue] {selectors}")

        target_element = None
        if selectors:
            for sel in selectors:
                node = soup.select_one(sel)
                if node:
                    target_element = node
                    break
        
        # Fallback to body if selector missed but we have content
        if not target_element:
            target_element = soup.body

        if target_element:
            # --- CLEANING & FORMATTING ---
            # We use the new function that cleans noise and injects metadata
            cleaned_markdown = format_content_for_llm(str(target_element), current)
            
            title = soup.title.string.strip() if soup.title and soup.title.string else "Page"
            
            # Save with Metadata Header
            saved_path = save_content_with_metadata(
                content=cleaned_markdown,
                url=current,
                title=title,
                output_dir=output_dir,
                extension=file_format
            )
            
            if saved_path:
                pages_saved += 1
                if verbose: console.print(f"[green]Saved:[/green] {saved_path}")
        else:
            skipped += 1
            if verbose: console.print(f"[yellow]No content found for {current}[/yellow]")

        visited.add(current)
        if not quiet: print_summary()
        time.sleep(delay)

        # Enqueue links logic (Standard BFS)
        if depth < max_depth:
            for a in soup.find_all("a", href=True):
                href = a["href"].strip()
                if href.startswith(("mailto:", "tel:", "javascript:", "#")):
                    continue
                next_url = ensure_relative_link(current, href)
                next_norm = normalize_url(next_url)
                
                if next_norm in visited:
                    continue
                if same_host and not is_same_domain(next_norm, base_domain):
                    continue
                
                queue.append((next_norm, depth + 1))

        # Checkpoint
        if pages_saved % 10 == 0:
            save_checkpoint(checkpoint_path, visited, list(queue))

    save_checkpoint(checkpoint_path, visited, list(queue))
    if not quiet: print_summary(newline=True)
    console.print(f"[bold green]Done. Saved {pages_saved} pages.[/bold green]")
