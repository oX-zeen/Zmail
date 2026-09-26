from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha256
from typing import Any


_IMAP_GROUPS = {
    "imap.gmail.com": ("gmail.com", "googlemail.com"),
    "outlook.office365.com": ("outlook.com", "hotmail.com", "live.com", "msn.com"),
    "imap.mail.yahoo.com": (
        "yahoo.com", "yahoo.co.uk", "yahoo.ca", "yahoo.com.au", "yahoo.co.in", "yahoo.in",
        "yahoo.fr", "yahoo.de", "yahoo.es", "yahoo.it", "yahoo.co.jp", "ymail.com", "rocketmail.com",
    ),
    "imap.mail.me.com": ("icloud.com", "me.com", "mac.com"),
    "imap.aol.com": ("aol.com", "aim.com", "verizon.net"),
    "imap.gmx.com": ("gmx.com",),
    "imap.gmx.net": ("gmx.net", "gmx.de", "gmx.at", "gmx.ch"),
    "imap.web.de": ("web.de",),
    "imap.mail.com": (
        "mail.com", "email.com", "usa.com", "myself.com", "post.com", "consultant.com", "europe.com",
        "asia.com", "dr.com", "engineer.com", "accountant.com", "techie.com", "contractor.net",
        "writeme.com", "iname.com", "cheerful.com", "workmail.com", "mail.org", "musician.org",
    ),
    "imap.zoho.com": ("zoho.com", "zohomail.com"),
    "imap.zoho.eu": ("zoho.eu",),
    "imap.yandex.com": ("yandex.com", "yandex.ru", "ya.ru"),
    "imap.fastmail.com": ("fastmail.com", "fastmail.fm", "sent.com"),
    "imap.mail.ru": ("mail.ru", "inbox.ru", "list.ru", "bk.ru", "internet.ru"),
    "imap.rambler.ru": ("rambler.ru", "lenta.ru", "autorambler.ru", "myrambler.ru", "ro.ru"),
    "imap.firstmail.ltd": ("firstmail.ltd",),
    "imap.poczta.onet.pl": ("onet.pl", "op.pl", "poczta.onet.pl"),
    "imap.wp.pl": ("wp.pl",),
    "poczta.interia.pl": ("interia.pl", "poczta.fm", "interia.eu", "int.pl"),
    "imap.poczta.gazeta.pl": ("gazeta.pl",),
    "poczta.o2.pl": ("o2.pl", "go2.pl", "tlen.pl"),
    "imap.orange.fr": ("orange.fr", "wanadoo.fr"),
    "imap.free.fr": ("free.fr",),
    "imap.laposte.net": ("laposte.net",),
    "imap.sfr.fr": ("sfr.fr", "neuf.fr"),
    "secureimap.t-online.de": ("t-online.de",),
    "imap.comcast.net": ("comcast.net",),
    "imap.mail.att.net": ("att.net", "sbcglobal.net", "bellsouth.net", "currently.com"),
    "mail.btinternet.com": ("btinternet.com", "btopenworld.com",),
    "imap.virginmedia.com": ("virginmedia.com", "ntlworld.com", "blueyonder.co.uk"),
    "imap.telstra.com": ("bigpond.com", "bigpond.net.au", "telstra.com"),
    "imap.naver.com": ("naver.com",),
    "imap.daum.net": ("daum.net", "hanmail.net"),
    "imap.qq.com": ("qq.com",),
    "imap.163.com": ("163.com",),
    "imap.126.com": ("126.com",),
    "imap.yeah.net": ("yeah.net",),
    "imap.sina.com": ("sina.com", "sina.cn"),
    "imap.seznam.cz": ("seznam.cz", "email.cz"),
    "imap.centrum.cz": ("centrum.cz", "atlas.cz"),
    "imapmail.libero.it": ("libero.it",),
    "in.virgilio.it": ("virgilio.it",),
    "imap.tiscali.it": ("tiscali.it",),
    "imaps.aruba.it": ("aruba.it",),
    "imap.rediffmail.com": ("rediffmail.com",),
    "imap.abv.bg": ("abv.bg",),
    "imap.mail.bg": ("mail.bg",),
    "imap.ukr.net": ("ukr.net",),
    "imap.i.ua": ("i.ua",),
    "imap.meta.ua": ("meta.ua",),
    "mail.inbox.lv": ("inbox.lv",),
    "imap.kpnmail.nl": ("kpnmail.nl", "planet.nl",),
    "imap.ziggo.nl": ("ziggo.nl", "home.nl", "chello.nl"),
}

IMAP_BY_DOMAIN = {
    domain: server
    for server, domains in _IMAP_GROUPS.items()
    for domain in domains
}


def imap_candidates(email: str, custom_server: str = "") -> list[str]:
    """Return a bounded set of IMAP hosts without sending credentials broadly."""
    if custom_server.strip():
        return [custom_server.strip()]
    domain = email.rsplit("@", 1)[-1].strip().lower()
    if not domain:
        return []
    known = IMAP_BY_DOMAIN.get(domain)
    if known:
        return [known]
    # For custom/company domains, try only the two conventional TLS hosts.
    return [f"imap.{domain}", f"mail.{domain}"]


def account_id(email: str, server: str = "") -> str:
    return sha256(f"{email.lower()}|{server.lower()}".encode()).hexdigest()[:16]


@dataclass(slots=True)
class Account:
    email: str
    password: str
    name: str = ""
    imap_server: str = ""
    port: int = 993
    folder: str = "INBOX"
    last_sync: str = ""
    id: str = ""

    def __post_init__(self) -> None:
        self.email = self.email.strip()
        self.name = self.name.strip()
        self.imap_server = self.imap_server.strip()
        self.folder = self.folder.strip() or "INBOX"
        self.port = int(self.port or 993)
        if not self.id:
            self.id = account_id(self.email, self.imap_server)

    @property
    def server(self) -> str:
        candidates = self.server_candidates
        return candidates[0] if candidates else ""

    @property
    def server_candidates(self) -> list[str]:
        return imap_candidates(self.email, self.imap_server)

    @property
    def label(self) -> str:
        return f"{self.name}  ·  {self.email}" if self.name else self.email

    @classmethod
    def from_dict(cls, raw: dict[str, Any], password: str) -> "Account":
        return cls(
            id=str(raw.get("id", "")),
            name=str(raw.get("name", "")),
            email=str(raw.get("email", "")),
            password=password,
            imap_server=str(raw.get("imap_server", "")),
            port=int(raw.get("port", 993)),
            folder=str(raw.get("folder", "INBOX")),
            last_sync=str(raw.get("last_sync", "")),
        )


@dataclass(slots=True)
class MessageHeader:
    uid: str
    subject: str
    sender: str
    date: str
    size: int = 0
    seen: bool = False
    search_blob: str = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.search_blob = f"{self.subject} {self.sender} {self.date}".casefold()


@dataclass(slots=True)
class MessageDetail:
    uid: str
    subject: str
    sender: str
    recipients: str
    date: str
    text: str
    html: str
    raw_size: int = 0
    attachments: tuple["MessageAttachment", ...] = ()


@dataclass(slots=True)
class MessageAttachment:
    filename: str
    content_type: str
    size: int
    data: bytes = field(repr=False)
    content_id: str = ""
    inline: bool = False


@dataclass(slots=True)
class SearchQuery:
    text: str = ""
    sender: str = ""
    subject: str = ""
    since: str = ""
    before: str = ""
    unread_only: bool = False

    @property
    def active(self) -> bool:
        return any((self.text, self.sender, self.subject, self.since, self.before, self.unread_only))
