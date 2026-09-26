from __future__ import annotations

import base64
import html
import re
from html.parser import HTMLParser
from urllib.parse import urlparse


BLOCK_TAGS = {
    "p", "div", "section", "article", "header", "footer", "table", "tr",
    "h1", "h2", "h3", "h4", "blockquote", "ul", "ol",
}
SKIP_TAGS = {"script", "style", "title", "iframe", "object", "embed", "form", "svg"}
INVISIBLE_RE = re.compile(
    r"[\u034f\u061c\u115f\u1160\u17b4\u17b5\u180e\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]"
)


def compact_plain_text(value: str) -> str:
    """Remove tracking/preheader whitespace without flattening real paragraphs."""
    value = INVISIBLE_RE.sub("", value or "").replace("\xa0", " ")
    lines = [re.sub(r"[\t ]+", " ", line).strip() for line in value.replace("\r", "").split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


class RichTextParser(HTMLParser):
    """Converts email HTML into compact, safe formatted text segments."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.segments: list[tuple[str, tuple[str, ...]]] = []
        self.tags: list[str] = []
        self.skip_depth = 0

    def _write(self, text: str) -> None:
        if self.skip_depth or not text:
            return
        tags = tuple(self.tags)
        if self.segments and self.segments[-1][1] == tags:
            previous, _ = self.segments[-1]
            self.segments[-1] = (previous + text, tags)
        else:
            self.segments.append((text, tags))

    def _newline(self) -> None:
        if not self.segments or self.segments[-1][0].endswith("\n"):
            return
        self._write("\n")

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag in SKIP_TAGS:
            self.skip_depth += 1
            return
        if self.skip_depth:
            return
        if tag in BLOCK_TAGS:
            self._newline()
        elif tag == "br":
            self._newline()
        elif tag == "li":
            self._newline()
            self._write("• ")
        elif tag == "hr":
            self._newline()
            self._write("─" * 54)
            self._newline()
        elif tag == "img":
            alt = compact_plain_text(dict(attrs).get("alt") or "")
            if alt:
                self._write(f"🖼 {alt}")
        mapping = {
            "b": "bold", "strong": "bold", "i": "italic", "em": "italic",
            "code": "code", "pre": "code", "h1": "h1", "h2": "h2",
            "h3": "h3", "blockquote": "quote", "a": "link",
        }
        style = mapping.get(tag)
        if style:
            self.tags.append(style)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in SKIP_TAGS:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        mapping = {
            "b": "bold", "strong": "bold", "i": "italic", "em": "italic",
            "code": "code", "pre": "code", "h1": "h1", "h2": "h2",
            "h3": "h3", "blockquote": "quote", "a": "link",
        }
        style = mapping.get(tag)
        if style and style in self.tags:
            self.tags.remove(style)
        if tag in BLOCK_TAGS:
            self._newline()

    def handle_data(self, data: str) -> None:
        if self.skip_depth:
            return
        cleaned = INVISIBLE_RE.sub("", data).replace("\xa0", " ")
        cleaned = re.sub(r"\s+", " ", cleaned)
        if not cleaned.strip():
            return
        if not self.segments or self.segments[-1][0].endswith("\n"):
            cleaned = cleaned.lstrip()
        self._write(cleaned)


SAFE_SKIP_TAGS = {"script", "iframe", "object", "embed", "form", "svg", "video", "audio"}
SAFE_DROP_TAGS = {"link", "base"}
SAFE_TAGS = {
    "p", "div", "span", "br", "hr", "table", "thead", "tbody", "tfoot", "tr", "td", "th",
    "ul", "ol", "li", "b", "strong", "i", "em", "u", "s", "blockquote", "pre", "code",
    "a", "img", "h1", "h2", "h3", "h4", "h5", "h6", "center", "font", "small", "sub", "sup",
    "section", "article", "header", "footer",
}
VOID_TAGS = {"br", "hr", "img"}
STRUCTURAL_ATTRS = {
    "width", "height", "align", "valign", "bgcolor", "colspan", "rowspan", "cellpadding", "cellspacing",
    "border", "dir", "lang", "title", "role", "aria-label",
}
GLOBAL_ATTRS = {"class", "id"}
UNSAFE_CSS_RE = re.compile(
    r"@import[^;]*(?:;|$)|url\s*\([^)]*\)|expression\s*\([^)]*\)|javascript\s*:|behavior\s*:|-moz-binding\s*:",
    re.IGNORECASE,
)


def _safe_css(value: str) -> str:
    value = re.sub(r"/\*.*?\*/", "", value or "", flags=re.DOTALL)
    value = UNSAFE_CSS_RE.sub("", value)
    return value.replace("\x00", "").strip()


def _safe_dimension(value: str) -> str:
    valid = re.fullmatch(r"\s*(?:\d+(?:\.\d+)?(?:px|pt|em|rem|%)?|auto)\s*", value, re.I)
    return value if valid else ""


class SafeHtmlParser(HTMLParser):
    """Sanitizes email markup while preserving its visual table/CSS layout."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.output: list[str] = []
        self.styles: list[str] = []
        self.skip_depth = 0
        self.ignore_depth = 0
        self.style_depth = 0
        self.style_buffer: list[str] = []
        self.body_style = ""
        self.body_bgcolor = ""

    @staticmethod
    def _attrs(attrs: list[tuple[str, str | None]]) -> dict[str, str]:
        return {str(key).lower(): value or "" for key, value in attrs}

    def _safe_attrs(self, tag: str, attrs: list[tuple[str, str | None]]) -> list[tuple[str, str]]:
        result: list[tuple[str, str]] = []
        for key, value in self._attrs(attrs).items():
            if key.startswith("on") or key in {"srcset", "formaction"}:
                continue
            if key == "style":
                safe = _safe_css(value)
                if safe:
                    result.append((key, safe))
            elif key in GLOBAL_ATTRS or key in STRUCTURAL_ATTRS:
                if key in {"width", "height"}:
                    value = _safe_dimension(value)
                if value:
                    result.append((key, value))
            elif tag == "a" and key == "href":
                if urlparse(value).scheme.lower() in {"http", "https", "mailto"}:
                    result.extend((("href", value), ("target", "_blank"), ("rel", "noopener noreferrer")))
            elif tag == "img" and key == "alt":
                result.append((key, value))
            elif tag == "img" and key == "src":
                scheme = urlparse(value).scheme.lower()
                if value.startswith("data:image/"):
                    result.append(("src", value))
                elif scheme in {"http", "https"} or value.startswith("//"):
                    remote_url = f"https:{value}" if value.startswith("//") else value
                    result.append(("src", remote_url))
                elif value.startswith("cid:"):
                    result.append(("data-zmail-cid", value))
        return result

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag in SAFE_DROP_TAGS:
            return
        if tag in SAFE_SKIP_TAGS:
            self.skip_depth += 1
            return
        if self.skip_depth:
            return
        if tag == "title":
            self.ignore_depth += 1
            return
        if self.ignore_depth:
            return
        if tag == "style":
            self.style_depth += 1
            self.style_buffer = []
            return
        if tag == "body":
            raw = self._attrs(attrs)
            self.body_style = _safe_css(raw.get("style", ""))
            self.body_bgcolor = raw.get("bgcolor", "")
            return
        if tag in {"html", "head", "meta"} or tag not in SAFE_TAGS:
            return
        safe_attrs = self._safe_attrs(tag, attrs)
        attrs_text = "".join(f' {key}="{html.escape(value, quote=True)}"' for key, value in safe_attrs)
        self.output.append(f"<{tag}{attrs_text}>")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in SAFE_DROP_TAGS:
            return
        if tag in SAFE_SKIP_TAGS:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if self.skip_depth:
            return
        if tag == "title":
            self.ignore_depth = max(0, self.ignore_depth - 1)
            return
        if self.ignore_depth:
            return
        if tag == "style":
            if self.style_depth:
                css = _safe_css("".join(self.style_buffer))
                if css:
                    self.styles.append(css)
            self.style_depth = max(0, self.style_depth - 1)
            self.style_buffer = []
            return
        if tag in SAFE_TAGS and tag not in VOID_TAGS:
            self.output.append(f"</{tag}>")

    def handle_data(self, data: str) -> None:
        if self.skip_depth or self.ignore_depth:
            return
        if self.style_depth:
            self.style_buffer.append(data)
        else:
            self.output.append(html.escape(data))


def embed_inline_images(raw_html: str, inline_images: dict[str, tuple[str, bytes]] | None = None) -> str:
    result = raw_html or ""
    for content_id, (content_type, payload) in (inline_images or {}).items():
        content_id = content_id.strip().strip("<>")
        if not content_id or not payload or not content_type.startswith("image/"):
            continue
        encoded = base64.b64encode(payload).decode("ascii")
        data_url = f"data:{content_type};base64,{encoded}"
        result = re.sub(rf"cid:{re.escape(content_id)}", data_url, result, flags=re.IGNORECASE)
    return result


def safe_email_document(
    raw_html: str,
    fallback_text: str,
    inline_images: dict[str, tuple[str, bytes]] | None = None,
) -> str:
    raw_html = embed_inline_images(raw_html, inline_images)
    if raw_html:
        parser = SafeHtmlParser()
        parser.feed(raw_html)
        styles = "".join(f"<style>{css}</style>" for css in parser.styles)
        body_style = parser.body_style
        if parser.body_bgcolor and re.fullmatch(r"#[0-9a-fA-F]{3,8}|[a-zA-Z]+", parser.body_bgcolor):
            body_style = f"background-color:{parser.body_bgcolor};{body_style}"
        style_attr = f' style="{html.escape(body_style, quote=True)}"' if body_style else ""
        content = f"{styles}<div class=\"zmail-email-body\"{style_attr}>{''.join(parser.output)}</div>"
    else:
        fallback = html.escape(compact_plain_text(fallback_text))
        content = f'<div class="zmail-email-body plain"><pre>{fallback}</pre></div>'

    return f"""<!doctype html><html><head><meta charset="utf-8">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data: https: http:; style-src 'unsafe-inline'; font-src data:; base-uri 'none'; form-action 'none'">
<style>html,body{{margin:0;min-height:100%;}}body{{font-family:Arial,Segoe UI,sans-serif;background:#fff;color:#202124;}}
.zmail-email-body{{box-sizing:border-box;min-height:100%;overflow-wrap:anywhere;}}img{{max-width:100%;height:auto}}
img[data-zmail-cid]{{display:inline-block;min-width:140px;min-height:44px;background:#eef1f5;border:1px dashed #aab3c0;color:#596579}}
pre{{white-space:pre-wrap;font:15px/1.6 Segoe UI,Arial,sans-serif;margin:0;padding:24px}}</style>
</head><body>{content}</body></html>"""


def safe_html_document(
    raw_html: str,
    fallback_text: str,
    title: str,
    language: str = "en",
    inline_images: dict[str, tuple[str, bytes]] | None = None,
) -> str:
    language = language if language in {"en", "ar"} else "en"
    iframe_document = safe_email_document(raw_html, fallback_text, inline_images)
    srcdoc = html.escape(iframe_document, quote=True)
    direction = "rtl" if language == "ar" else "ltr"
    return f"""<!doctype html><html lang="{language}" dir="{direction}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title>
<style>*{{box-sizing:border-box}}html,body,.stage{{height:100%;margin:0}}body{{background:#080b12}}.stage{{padding:6px}}
iframe{{display:block;width:100%;height:100%;border:0;border-radius:10px;background:#fff}}</style></head>
<body><div class="stage"><iframe title="{html.escape(title, quote=True)}" referrerpolicy="no-referrer"
sandbox="allow-popups allow-popups-to-escape-sandbox" srcdoc="{srcdoc}"></iframe></div></body></html>"""
