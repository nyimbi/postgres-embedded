"""Text turned into something a vector store can hold.

Pure helpers: no server, no model, no third-party dependency. They cover the
simple case of a store -> chunk -> embed pipeline; anything smarter (semantic,
entity-aware or graph-aware splitting) belongs to a real chunker, such as
Semantica's ``semantica.split``.
"""

from html.parser import HTMLParser
from pathlib import Path
from typing import Any, List, Optional, Sequence
import re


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


def _read_document_source(source: Any) -> str:
    if isinstance(source, Path):
        return source.read_text(encoding='utf-8', errors='replace')
    if isinstance(source, str):
        try:
            pth = Path(source)
            if pth.exists() and pth.is_file() and pth.suffix.lower() in {'.txt', '.rst', '.html', '.htm', '.md'}:
                return pth.read_text(encoding='utf-8', errors='replace')
        except OSError:
            pass
        return source
    raise TypeError(f'source must be str or Path, got {type(source).__name__}')


def _normalize_format(fmt: Optional[str], source: Any = None) -> str:
    if fmt:
        f = fmt.lower().lstrip('.')
        if f in ('htm',): f = 'html'
        if f in ('markdown',): f = 'md'
        if f not in ('txt', 'rst', 'html', 'md'):
            raise ValueError(f"format must be one of txt/rst/html/md, got {fmt!r}")
        return f
    if isinstance(source, Path):
        ext = source.suffix.lower().lstrip('.')
        if ext == 'htm': ext = 'html'
        if ext in ('txt', 'rst', 'html', 'md'): return ext
    if isinstance(source, str):
        try:
            pth = Path(source)
            if pth.exists() and pth.is_file():
                ext = pth.suffix.lower().lstrip('.')
                if ext == 'htm': ext = 'html'
                if ext in ('txt', 'rst', 'html', 'md'): return ext
        except OSError:
            pass
    return 'txt'


def document_to_text(source: Any, *, format: Optional[str] = None) -> str:
    '''Read/normalize a document (txt/rst/html/md) into plain text.'''
    raw = _read_document_source(source)
    fmt = _normalize_format(format, source)
    if fmt == 'html':
        return html_to_text(raw)
    if fmt == 'rst':
        lines = []
        for line in raw.splitlines():
            if re.match(r'^\.\. ', line):
                continue
            line = re.sub(r':[a-zA-Z0-9_-]+:`([^`]+)`', r'\1', line)
            line = re.sub(r'`([^`]+)`_', r'\1', line)
            line = re.sub(r'`([^`]+)`', r'\1', line)
            lines.append(line)
        return '\n'.join(lines).strip()
    return raw.strip()


def _chunk_with_chonkie(text: str, *, size: int = 1000, overlap: int = 200) -> List[str]:
    '''Chunk using chonkie when installed. Raises ImportError if unavailable.'''
    # Try common chonkie APIs (versions vary)
    try:
        from chonkie import RecursiveChunker  # type: ignore
        try:
            chunker = RecursiveChunker(chunk_size=size, chunk_overlap=overlap)
        except TypeError:
            chunker = RecursiveChunker(chunk_size=size)
        chunks = chunker.chunk(text)
        out = []
        for c in chunks:
            val = getattr(c, 'text', None) or getattr(c, 'content', None) or str(c)
            val = str(val).strip()
            if val:
                out.append(val)
        if out:
            return out
    except ImportError:
        raise
    except Exception:
        pass
    try:
        from chonkie import TokenChunker  # type: ignore
        try:
            chunker = TokenChunker(chunk_size=size, chunk_overlap=overlap)
        except TypeError:
            try:
                chunker = TokenChunker(chunk_size=size)
            except TypeError:
                chunker = TokenChunker()
        chunks = chunker.chunk(text)
        out = []
        for c in chunks:
            val = getattr(c, 'text', None) or getattr(c, 'content', None) or str(c)
            val = str(val).strip()
            if val:
                out.append(val)
        if out:
            return out
    except Exception:
        pass
    from chonkie import SentenceChunker  # type: ignore
    try:
        chunker = SentenceChunker(chunk_size=size, chunk_overlap=overlap)
    except TypeError:
        chunker = SentenceChunker()
    chunks = chunker.chunk(text)
    out = []
    for c in chunks:
        val = getattr(c, 'text', None) or getattr(c, 'content', None) or str(c)
        val = str(val).strip()
        if val:
            out.append(val)
    return out


def chunk_document(source: Any, *, format: Optional[str] = None, size: int = 1000,
                   overlap: int = 200, unit: str = 'chars',
                   chunker: str = 'auto') -> List[str]:
    '''Chunk a txt/rst/html/md document.

    ``chunker``: 'auto' (use chonkie if installed, else simple), 'chonkie', or 'simple'.
    '''
    text = document_to_text(source, format=format)
    if not text:
        return []
    if chunker not in ('auto', 'chonkie', 'simple'):
        raise ValueError(f"chunker must be 'auto', 'chonkie', or 'simple', got {chunker!r}")
    if chunker in ('auto', 'chonkie'):
        try:
            return _chunk_with_chonkie(text, size=size, overlap=overlap)
        except ImportError:
            if chunker == 'chonkie':
                raise
        except Exception:
            if chunker == 'chonkie':
                raise
    return chunk_text(text, size=size, overlap=overlap, unit=unit)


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
