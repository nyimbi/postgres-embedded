"""Text turned into something a vector store can hold.

Pure helpers: no server, no model, no third-party dependency. They cover the
simple case of a store -> chunk -> embed pipeline; anything smarter (semantic,
entity-aware or graph-aware splitting) belongs to a real chunker, such as
Semantica's ``semantica.split``.
"""

from html.parser import HTMLParser
from typing import List


class _TextExtractor(HTMLParser):
    """Collects visible text, dropping script/style and keeping block breaks."""

    _SKIP = frozenset({'script', 'style', 'noscript', 'template', 'svg'})
    _BLOCK = frozenset({
        'p', 'div', 'br', 'li', 'tr', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
        'section', 'article', 'header', 'footer', 'pre', 'blockquote', 'table',
    })

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self._parts : List[str] = []
        self._skipping = 0

    def handle_starttag(self, tag, attrs):
        if tag in self._SKIP:
            self._skipping += 1
        elif tag in self._BLOCK:
            self._parts.append('\n')

    def handle_endtag(self, tag):
        if tag in self._SKIP:
            self._skipping = max(0, self._skipping - 1)
        elif tag in self._BLOCK:
            self._parts.append('\n')

    def handle_data(self, data):
        if not self._skipping:
            self._parts.append(data)

    def text(self) -> str:
        raw = ''.join(self._parts)
        lines = [' '.join(line.split()) for line in raw.splitlines()]
        return '\n\n'.join(line for line in lines if line)


def html_to_text(html : str) -> str:
    """Visible text of an HTML document.

    Scripts, styles, SVG and templates are dropped; block elements become
    paragraph breaks; runs of whitespace collapse.

    Args:
        html: the document.

    Returns:
        Plain text, paragraphs separated by a blank line.
    """
    assert isinstance(html, str)
    parser = _TextExtractor()
    parser.feed(html)
    parser.close()
    return parser.text()


def chunk_text(text : str, *, size : int = 1000, overlap : int = 200,
               unit : str = 'chars') -> List[str]:
    """Split text into overlapping chunks, on whitespace when possible.

    A deliberately plain splitter: for semantic or structure-aware chunking
    use a dedicated library. Chunks are cut at the last whitespace inside the
    window when there is one, so words stay whole.

    Args:
        text: the document.
        size: maximum chunk length, in ``unit``.
        overlap: how much consecutive chunks share; must be smaller than ``size``.
        unit: ``'chars'`` or ``'words'``.

    Returns:
        The chunks, in order. Empty input gives ``[]``.
    """
    assert isinstance(text, str)
    if size <= 0:
        raise ValueError(f'size must be positive, got {size}')
    if overlap < 0 or overlap >= size:
        raise ValueError(f'overlap must be in [0, size), got {overlap} with size {size}')
    if unit not in ('chars', 'words'):
        raise ValueError(f"unit must be 'chars' or 'words', got {unit!r}")

    if unit == 'words':
        words = text.split()
        step = size - overlap
        return [' '.join(words[start:start + size]).strip()
                for start in range(0, len(words), step)
                if words[start:start + size]]

    # Char mode: both edges snapped to whitespace, so no chunk starts or ends
    # inside a word. The overlap is therefore approximate, never exact.
    chunks = []
    start = 0
    length = len(text)
    while start < length:
        end = min(start + size, length)
        if end < length:
            cut = text.rfind(' ', start, end)
            if cut > start:
                end = cut
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= length:
            break
        next_start = max(end - overlap, start + 1)
        while next_start < length and text[next_start - 1] != ' ':
            next_start += 1
        start = next_start
    return chunks
