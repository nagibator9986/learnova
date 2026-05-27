import re
import secrets
from pathlib import Path

from flask import current_app
from PIL import Image


ALLOWED_HTML_TAGS = {
    "a",
    "blockquote",
    "br",
    "code",
    "em",
    "h1",
    "h2",
    "h3",
    "h4",
    "hr",
    "li",
    "ol",
    "p",
    "pre",
    "strong",
    "ul",
}
ALLOWED_HTML_ATTRIBUTES = {
    "a": ["href", "title", "target", "rel"],
}
ALLOWED_HTML_PROTOCOLS = {"http", "https", "mailto"}


def slugify(value: str) -> str:
    """Generate a URL-safe slug supporting Cyrillic via transliteration."""
    if not value:
        return ""
    table = str.maketrans(
        {
            "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e",
            "ё": "yo", "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k",
            "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
            "с": "s", "т": "t", "у": "u", "ф": "f", "х": "h", "ц": "ts",
            "ч": "ch", "ш": "sh", "щ": "sch", "ъ": "", "ы": "y", "ь": "",
            "э": "e", "ю": "yu", "я": "ya",
        }
    )
    s = value.strip().lower().translate(table)
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s or secrets.token_hex(4)


def ensure_unique_slug(model, base_slug: str, exclude_id: int | None = None) -> str:
    """Ensure a slug is unique within the given model."""
    slug = base_slug
    counter = 2
    while True:
        q = model.query.filter_by(slug=slug)
        if exclude_id is not None:
            q = q.filter(model.id != exclude_id)
        if q.first() is None:
            return slug
        slug = f"{base_slug}-{counter}"
        counter += 1


def save_uploaded_image(file_storage, subfolder: str) -> str:
    """Save an uploaded image and return relative path for use in <img src>."""
    if not file_storage or not file_storage.filename:
        return ""
    ext = Path(file_storage.filename).suffix.lower().lstrip(".")
    if ext not in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]:
        return ""

    try:
        Image.open(file_storage.stream).verify()
    except Exception:
        return ""
    finally:
        file_storage.stream.seek(0)

    unique = f"{secrets.token_hex(8)}.{ext}"
    target_dir = Path(current_app.config["UPLOAD_FOLDER"]) / subfolder
    target_dir.mkdir(parents=True, exist_ok=True)
    path = target_dir / unique
    file_storage.save(path)
    return f"uploads/{subfolder}/{unique}"


def sanitize_html(value: str | None) -> str:
    """Allow simple lesson/course formatting while stripping unsafe HTML."""
    if not value:
        return ""

    import bleach

    cleaned = bleach.clean(
        value,
        tags=ALLOWED_HTML_TAGS,
        attributes=ALLOWED_HTML_ATTRIBUTES,
        protocols=ALLOWED_HTML_PROTOCOLS,
        strip=True,
    )
    return bleach.linkify(cleaned)
