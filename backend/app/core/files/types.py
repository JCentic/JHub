"""What a file really is, decided by its contents."""

from io import BytesIO
from zipfile import BadZipFile, ZipFile

OFFICE = "application/vnd.openxmlformats-officedocument."
# The extension, then the folder every such file has inside, then its type.
OFFICE_TYPES = {
    ".docx": ("word/", OFFICE + "wordprocessingml.document"),
    ".xlsx": ("xl/", OFFICE + "spreadsheetml.sheet"),
    ".pptx": ("ppt/", OFFICE + "presentationml.presentation"),
}


def image_type(data: bytes) -> tuple[str, str] | None:
    """(content type, extension). No SVG: it can run code."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png", ".png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg", ".jpg"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif", ".gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp", ".webp"
    return None


def document_type(name: str, data: bytes) -> tuple[str, str] | None:
    """Pictures, PDF, Word, Excel, PowerPoint and plain text."""
    if image := image_type(data):
        return image
    if data.startswith(b"%PDF-"):
        return "application/pdf", ".pdf"
    suffix = "." + name.rsplit(".", 1)[-1].lower()
    if suffix in OFFICE_TYPES:
        folder, content_type = OFFICE_TYPES[suffix]
        return (content_type, suffix) if _is_office(data, folder) else None
    # Text has no marker of its own, but a program is full of zero bytes.
    if suffix == ".txt" and data and b"\x00" not in data:
        return "text/plain", suffix
    return None


def _is_office(data: bytes, folder: str) -> bool:
    try:
        with ZipFile(BytesIO(data)) as archive:
            names = archive.namelist()
    except BadZipFile:
        return False
    return "[Content_Types].xml" in names and any(n.startswith(folder) for n in names)
