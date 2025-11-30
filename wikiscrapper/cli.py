import typer
from typing_extensions import Annotated
from rich.console import Console
from urllib.parse import urlparse
from pathlib import Path

from . import core

# Re-initialize the Typer app so __main__.py can import it
app = typer.Typer(name="wikiscrapper", help="Scrape documentation sites (compact CLI)", add_completion=False)
console = Console()

# --- Flags Configuration ---
OptOut = Annotated[str, typer.Option("-o", "--output", help="Output directory (default: ./llm_docs)")]
OptDepth = Annotated[int, typer.Option("-d", "--depth", help="Depth (0=start only).")]
# Explicitly allow user to pass a CSS selector
OptSelector = Annotated[str, typer.Option("-s", "--selector", help="CSS selector (comma-separated). If omitted, auto-detect.)")]
OptFormat = Annotated[str, typer.Option("-f", "--format", help="Output format: md or txt")]
OptJs = Annotated[bool, typer.Option("-j", "--js", help="Enable JS render (Playwright, opt-in)")]
OptFresh = Annotated[bool, typer.Option("-F", "--fresh", help="Ignore existing checkpoint and start fresh")]
OptQuiet = Annotated[bool, typer.Option("-q", "--quiet", help="Quiet mode (compact progress)")]
OptVerbose = Annotated[bool, typer.Option("-v", "--verbose", help="Verbose mode (show saved paths and warnings)")]
OptMode = Annotated[str, typer.Option("--mode", help="Preset mode: 'docs' (default) or 'site')")]
OptNoRobots = Annotated[bool, typer.Option("--no-robots", help="Ignore robots.txt (use responsibly).")]

@app.command()
def run(
    url: Annotated[str, typer.Argument(..., metavar="START_URL")],
    output: OptOut = "llm_docs",
    depth: OptDepth = 1,
    selector: OptSelector = None,
    file_format: OptFormat = "md",
    delay: float = 1.0,
    ua: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0 Safari/537.36",
    js: OptJs = False,
    fresh: OptFresh = False,
    quiet: OptQuiet = False,
    verbose: OptVerbose = False,
    mode: OptMode = "docs",
    checkpoint: str = "wikiscrapper-checkpoint.json",
    no_robots: OptNoRobots = False,
):
    """
    Runs the scraper. 
    Example: python -m wikiscrapper https://gsap.com/docs --selector "article"
    """
    
    # 1. Input Validation
    if file_format not in ("md", "txt"):
        console.print("[red]--format must be 'md' or 'txt'[/red]")
        raise typer.Exit(1)

    parsed = urlparse(url)
    if not parsed.netloc:
        console.print(f"[red]Invalid URL: {url}[/red]")
        raise typer.Exit(1)

    out_path = Path(output).expanduser().resolve()
    out_path.mkdir(parents=True, exist_ok=True)

    if mode not in ("docs", "site"):
        console.print(f"[yellow]Unknown mode '{mode}', defaulting to 'docs'[/yellow]")
        mode = "docs"

    # 2. User Feedback
    console.print(f"--- [green]WikiScrapper v2 (LLM-Optimized)[/green] ---")
    console.print(f"URL: {url}  Mode: {mode}  Out: {out_path}")
    console.print(f"Selector: {selector or '(auto)'}  Depth: {depth}  Format: {file_format}  JS: {js}")
    
    if no_robots:
        console.print("[yellow]Warning: running with --no-robots (ignoring robots.txt).[/yellow]")
    console.print("-----------------------------")

    # 3. Execute Core Logic
    # Ensure we pass all CLI arguments to the core function
    core.run_scrape(
        start_url=url,
        output_dir=str(out_path),
        selector=selector,
        max_depth=depth,
        user_agent=ua,
        delay=delay,
        file_format=file_format,
        same_host=(mode == "docs"),
        max_pages=0,
        checkpoint_path=checkpoint,
        js_render=js,
        ignore_checkpoint=fresh,
        quiet=quiet,
        verbose=verbose,
        no_robots=no_robots,
    )

# This block is not strictly necessary if using __main__.py, 
# but good for standalone testing of this file.
if __name__ == "__main__":
    app()
