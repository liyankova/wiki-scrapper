import os
import json
from urllib.parse import urlparse
from pathlib import Path

def get_filename_from_url(url: str, ext: str = "md") -> str:
    """Generates a filesystem-safe filename from URL."""
    parsed = urlparse(url)
    path = parsed.path.strip("/")
    if not path:
        path = "index"
    
    # Slugify path
    safe_path = path.replace("/", "-").replace("\\", "-")
    # Ensure extension
    if not safe_path.endswith(f".{ext}"):
        safe_path += f".{ext}"
    return safe_path

def save_content_with_metadata(content: str, url: str, title: str, output_dir: str, extension: str = "md"):
    """
    Saves content with a YAML frontmatter header for LLM context.
    """
    domain = urlparse(url).netloc
    # Create domain subfolder
    full_output_dir = os.path.join(output_dir, domain)
    os.makedirs(full_output_dir, exist_ok=True)

    filename = get_filename_from_url(url, extension)
    file_path = os.path.join(full_output_dir, filename)

    # Add Metadata Header
    header = f"""---
url: {url}
title: {title}
source_domain: {domain}
---

# {title}

"""
    # Combine header + cleaned content
    final_content = header + content

    try:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(final_content)
        return file_path
    except Exception as e:
        print(f"Error saving {file_path}: {e}")
        return None

# --- RESTORED CHECKPOINT FUNCTIONS ---

def save_checkpoint(path: str, visited: set, queue: list):
    data = {
        "visited": list(visited),
        "queue": queue
    }
    try:
        with open(path, "w") as f:
            json.dump(data, f)
    except Exception:
        pass

def load_checkpoint(path: str):
    if not os.path.exists(path):
        return set(), []
    try:
        with open(path, "r") as f:
            data = json.load(f)
            return set(data.get("visited", [])), data.get("queue", [])
    except Exception:
        return set(), []
