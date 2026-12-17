"""Fetching pages, for a store-then-embed pipeline.

Standard library only: no crawler, no selector engine, no scraping stack.
``fetch_page`` does one conditional GET and returns the page with the metadata
worth storing (final URL, status, ETag, Last-Modified, content hash);
``fetch_sitemap`` lists URLs from a sitemap or a sitemap index.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from urllib.parse import urljoin
import hashlib
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

from .text import html_to_text

DEFAULT_USER_AGENT = 'postgres-embedded (+https://github.com/nyimbi/postgres-embedded)'
_HTML_TYPES = ('text/html', 'application/xhtml+xml')


@dataclass
class FetchedPage:
    """One fetched document.

    Attributes:
        url: the URL as requested.
        final_url: after redirects.
        status: HTTP status; 304 means "unchanged", and text/html are then None.
        content_type: the Content-Type header, without parameters.
        html: the body, when it is HTML.
        text: visible text (HTML converted), or the body as-is for text types.
        etag, last_modified: pass back to ``fetch_page`` for a conditional GET.
        content_hash: sha256 of the raw body, for deduplication.
    """

    url : str
    final_url : str
    status : int
    content_type : str = ''
    html : Optional[str] = None
    text : Optional[str] = None
    etag : Optional[str] = None
    last_modified : Optional[str] = None
    content_hash : Optional[str] = None
    headers : dict = field(default_factory=dict)

    @property
    def not_modified(self) -> bool:
        return self.status == 304


def _charset(content_type : str) -> str:
    for part in content_type.split(';')[1:]:
        key, _, value = part.strip().partition('=')
        if key.lower() == 'charset' and value:
            return value.strip('"\'')
    return 'utf-8'


def fetch_page(url : str, *, timeout : float = 20.0, etag : Optional[str] = None,
               last_modified : Optional[str] = None,
               user_agent : str = DEFAULT_USER_AGENT) -> FetchedPage:
    """GET one URL, optionally conditionally.

    Args:
        url: http(s) URL.
        timeout: seconds.
        etag: from a previous :class:`FetchedPage`; sends ``If-None-Match``.
        last_modified: from a previous fetch; sends ``If-Modified-Since``.
        user_agent: the User-Agent header.

    Returns:
        A :class:`FetchedPage`. A ``304`` comes back with status 304 and no body
        rather than raising.

    Raises:
        urllib.error.HTTPError: for any other non-2xx status.
    """
    if not url.startswith(('http://', 'https://')):
        raise ValueError(f'only http(s) URLs are supported, got {url!r}')
    headers = {'User-Agent': user_agent, 'Accept-Encoding': 'identity'}
    if etag:
        headers['If-None-Match'] = etag
    if last_modified:
        headers['If-Modified-Since'] = last_modified

    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read()
            content_type = (response.headers.get('Content-Type') or '').split(';')[0].strip().lower()
            page = FetchedPage(
                url=url, final_url=response.geturl(), status=response.status,
                content_type=content_type,
                etag=response.headers.get('ETag'),
                last_modified=response.headers.get('Last-Modified'),
                content_hash=hashlib.sha256(body).hexdigest(),
                headers=dict(response.headers))
            _fill_body(page, body, response.headers.get('Content-Type') or '')
            return page
    except urllib.error.HTTPError as error:
        if error.code == 304:
            return FetchedPage(
                url=url, final_url=error.geturl() or url, status=304,
                etag=error.headers.get('ETag'),
                last_modified=error.headers.get('Last-Modified'))
        raise


def _fill_body(page : FetchedPage, body : bytes, raw_content_type : str) -> None:
    """Decode the body into page.html and page.text."""
    charset = _charset(raw_content_type)
    decoded = body.decode(charset, errors='replace')
    if page.content_type in _HTML_TYPES:
        page.html = decoded
        page.text = html_to_text(decoded)
    elif page.content_type.startswith('text/') or page.content_type.endswith(('json', 'xml')):
        page.text = decoded


def fetch_sitemap(url : str, *, timeout : float = 20.0,
                  user_agent : str = DEFAULT_USER_AGENT,
                  _depth : int = 1) -> List[str]:
    """Page URLs from a sitemap, following one level of sitemap index.

    Args:
        url: sitemap.xml or a sitemap index.
        timeout: seconds per request.
        user_agent: the User-Agent header.
        _depth: internal recursion guard.

    Returns:
        The ``<loc>`` values, child sitemaps expanded.
    """
    request = urllib.request.Request(url, headers={'User-Agent': user_agent})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        root = ET.fromstring(response.read())

    def local(tag : str) -> str:
        return tag.rsplit('}', 1)[-1]

    locations = [element.text.strip() for element in root.iter()
                 if local(element.tag) == 'loc' and element.text]
    if local(root.tag) == 'sitemapindex' and _depth > 0:
        expanded : List[str] = []
        for child in locations:
            expanded.extend(fetch_sitemap(urljoin(url, child), timeout=timeout,
                                          user_agent=user_agent, _depth=_depth - 1))
        return expanded
    return locations
