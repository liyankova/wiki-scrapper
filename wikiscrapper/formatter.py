from urllib.parse import urljoin
from bs4 import BeautifulSoup
from markdownify import markdownify as md

def format_content_for_llm(html_content: str, base_url: str) -> str:
    """
    Converts HTML to clean Markdown, removing navbars, footers, and UI noise.
    """
    if not html_content:
        return ""

    soup = BeautifulSoup(html_content, "html.parser")

    # 1. AGGRESSIVE CLEANING
    # Remove tags that are useless for LLM context
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "iframe", "svg", "noscript", "form", "button"]):
        tag.decompose()

    # Remove elements by common UI class names (Bootstrap, Tailwind, etc.)
    noisy_classes = [
        "sidebar", "navbar", "menu", "cookie-consent", "ad-banner", 
        "pagination", "breadcrumbs", "social-share", "toc"
    ]
    for cls in noisy_classes:
        for tag in soup.select(f".{cls}, [id*='{cls}']"):
            tag.decompose()

    # 2. FIX LINKS (Make them absolute)
    for a in soup.find_all("a", href=True):
        try:
            a["href"] = urljoin(base_url, a["href"])
        except:
            continue

    for img in soup.find_all("img", src=True):
        try:
            img["src"] = urljoin(base_url, img["src"])
        except:
            continue

    # 3. CONVERT TO MARKDOWN
    # We remove 'a' tags from stripping so links are preserved, 
    # but strip images if you want text-only (optional).
    # heading_style="ATX" gives us standard # headers.
    markdown_text = md(str(soup), heading_style="ATX")

    # Post-processing cleanup (remove excessive newlines)
    import re
    markdown_text = re.sub(r'\n{3,}', '\n\n', markdown_text)
    
    return markdown_text.strip()

# Maintain backward compatibility if other files import these (optional)
def html_to_markdown(element):
    return md(str(element), heading_style="ATX")

def html_to_text(element):
    return element.get_text(separator="\n", strip=True)
