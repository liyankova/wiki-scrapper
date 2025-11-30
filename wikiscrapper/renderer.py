# wikiscrapper/renderer.py

from playwright.sync_api import sync_playwright
import time

def render_page(url: str, timeout: int = 30000, user_agent: str = None) -> str:
    """
    Renders a webpage using Playwright (Headless Chrome) to execute JS.
    Returns the full HTML after the network is idle.
    """
    with sync_playwright() as p:
        # Launch browser (headless for speed)
        browser = p.chromium.launch(headless=True)
        
        # Create context with custom User-Agent if provided
        context_args = {}
        if user_agent:
            context_args["user_agent"] = user_agent
            
        context = browser.new_context(**context_args)
        
        try:
            page = context.new_page()
            
            # Set explicit timeout
            page.set_default_timeout(timeout)
            
            # Navigate and wait for 'networkidle' (no connections for 500ms)
            # This ensures most initial JS/SPA content is loaded.
            page.goto(url, wait_until="networkidle")
            
            # Optional: Scroll to bottom to trigger lazy loading images/content
            # page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            # time.sleep(1) # Wait a bit for lazy loads
            
            content = page.content()
            return content
            
        except Exception as e:
            # Re-raise exception to be handled by core.py
            raise RuntimeError(f"Playwright rendering failed: {e}")
            
        finally:
            browser.close()
