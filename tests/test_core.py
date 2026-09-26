import tempfile
import unittest
from pathlib import Path

from email import policy
from email.parser import BytesParser

from zeenmail.models import Account, IMAP_BY_DOMAIN, MessageHeader, SearchQuery, imap_candidates
from zeenmail.imap_client import FastImapClient, MailError, _attachments, build_search_criteria
from zeenmail.help_content import HELP_TOPICS, topic_for_email
from zeenmail.rendering import RichTextParser, compact_plain_text, safe_email_document, safe_html_document
from zeenmail.storage import AccountStore
from zeenmail.app import STRINGS, force_ltr, layout_independent_control_key, safe_attachment_filename


class ModelTests(unittest.TestCase):
    def test_server_detection_and_search(self):
        account = Account(email="Test@Gmail.com", password="secret")
        self.assertEqual(account.server, "imap.gmail.com")
        header = MessageHeader("1", "Hello World", "A Person", "2026-01-01")
        self.assertIn("hello", header.search_blob)


class InterfaceTests(unittest.TestCase):
    def test_both_languages_have_the_same_ui_keys(self):
        self.assertEqual(set(STRINGS["en"]), set(STRINGS["ar"]))

    def test_email_text_is_forced_left_to_right(self):
        value = force_ltr("hello@example.com")
        self.assertEqual(value[0], "\u200e")
        self.assertEqual(value[-1], "\u200e")

    def test_control_shortcuts_follow_physical_keys_in_arabic_layout(self):
        self.assertEqual(layout_independent_control_key(67, "ؤ"), "c")
        self.assertEqual(layout_independent_control_key(86, "ر"), "v")
        self.assertEqual(layout_independent_control_key(88, "ء"), "x")
        self.assertEqual(layout_independent_control_key(65, "ش"), "a")
        self.assertIsNone(layout_independent_control_key(67, "c"))

    def test_help_topics_are_bilingual(self):
        for topic in HELP_TOPICS.values():
            self.assertEqual(set(topic["title"]), {"en", "ar"})
            self.assertEqual(set(topic["body"]), {"en", "ar"})


class ProviderDetectionTests(unittest.TestCase):
    def test_many_domains_have_automatic_settings(self):
        self.assertGreaterEqual(len(IMAP_BY_DOMAIN), 100)
        self.assertEqual(imap_candidates("person@ymail.com"), ["imap.mail.yahoo.com"])
        self.assertEqual(imap_candidates("person@bk.ru"), ["imap.mail.ru"])
        self.assertEqual(imap_candidates("person@wp.pl"), ["imap.wp.pl"])

    def test_custom_domain_has_bounded_safe_fallbacks(self):
        self.assertEqual(
            imap_candidates("person@example.company"),
            ["imap.example.company", "mail.example.company"],
        )

    def test_email_detector_opens_matching_password_guide(self):
        topic, server, known = topic_for_email("person@gmail.com")
        self.assertEqual((topic, server, known), ("google", "imap.gmail.com", True))


class RenderingTests(unittest.TestCase):
    def test_rich_parser_removes_script(self):
        parser = RichTextParser()
        parser.feed("<h1>Hello</h1><script>bad()</script><p>World</p>")
        text = "".join(value for value, _tags in parser.segments)
        self.assertIn("Hello", text)
        self.assertIn("World", text)
        self.assertNotIn("bad", text)

    def test_rich_parser_removes_hidden_preheader_spacing(self):
        parser = RichTextParser()
        parser.feed("<title>Hidden title</title><div>&nbsp;\u200c&nbsp;\u200c</div><table><tr><td>Hello</td></tr></table><p>World</p>")
        text = "".join(value for value, _tags in parser.segments)
        self.assertEqual(text.strip(), "Hello\nWorld")
        self.assertNotIn("Hidden title", text)

    def test_plain_text_spacing_is_compact(self):
        self.assertEqual(compact_plain_text("\u200c  \n\n\n\n Hello   world \n\n Done "), "Hello world\n\nDone")

    def test_safe_html_blocks_active_content_and_loads_remote_images(self):
        result = safe_html_document(
            '<script>alert(1)</script><img src="https://tracker/x"><b>Safe</b>', "", "Title"
        )
        self.assertNotIn("alert", result)
        self.assertIn('src=&quot;https://tracker/x&quot;', result)
        self.assertNotIn("data-zmail-src", result)
        self.assertNotIn("load-images", result)
        self.assertIn("Safe", result)

    def test_safe_html_preserves_email_layout_without_active_content(self):
        result = safe_html_document(
            '<link rel="stylesheet" href="https://tracker/style.css">'
            '<style>.card{width:600px;background:#fff}</style><table class="card" width="600" '
            'style="margin:auto" onclick="bad()"><tr><td>Hello</td></tr></table>',
            "", "Styled", "ar",
        )
        self.assertIn("width:600px", result)
        self.assertIn("margin:auto", result)
        self.assertNotIn("onclick", result)
        self.assertNotIn("style.css", result)
        self.assertIn("Hello", result)
        self.assertIn('lang="ar"', result)

    def test_inline_cid_images_are_embedded_in_the_safe_document(self):
        result = safe_email_document(
            '<img src="cid:brand-logo"><p>Hello</p>', "",
            {"brand-logo": ("image/png", b"png-bytes")},
        )
        self.assertIn("data:image/png;base64,", result)
        self.assertNotIn("cid:brand-logo", result)
        self.assertIn("Hello", result)


class AttachmentTests(unittest.TestCase):
    def test_mime_attachments_are_extracted_with_inline_images(self):
        raw = (
            b'MIME-Version: 1.0\r\nContent-Type: multipart/related; boundary="x"\r\n\r\n'
            b'--x\r\nContent-Type: text/html\r\n\r\n<img src="cid:logo">\r\n'
            b'--x\r\nContent-Type: image/png\r\nContent-ID: <logo>\r\n'
            b'Content-Disposition: inline; filename="logo.png"\r\n'
            b'Content-Transfer-Encoding: base64\r\n\r\ncG5n\r\n'
            b'--x\r\nContent-Type: application/pdf\r\n'
            b'Content-Disposition: attachment; filename="guide.pdf"\r\n'
            b'Content-Transfer-Encoding: base64\r\n\r\ncGRm\r\n--x--\r\n'
        )
        message = BytesParser(policy=policy.default).parsebytes(raw)
        items = _attachments(message)
        self.assertEqual(len(items), 2)
        self.assertTrue(items[0].inline)
        self.assertEqual(items[0].content_id, "logo")
        self.assertEqual(items[1].filename, "guide.pdf")

    def test_attachment_filename_blocks_traversal_and_windows_devices(self):
        self.assertEqual(safe_attachment_filename("../../invoice.pdf"), "invoice.pdf")
        self.assertEqual(safe_attachment_filename("CON.txt"), "_CON.txt")


class _FakeMailbox:
    def __init__(self):
        self.fetch_calls = []

    def select(self, folder, readonly=True):
        return "OK", [b"60"]

    def uid(self, command, *args):
        if command == "search":
            return "OK", [b" ".join(str(i).encode() for i in range(1, 61))]
        if command == "fetch":
            uid_set, query = args
            self.fetch_calls.append((uid_set, query))
            rows = []
            for uid in uid_set.split(","):
                meta = f"1 (UID {uid} FLAGS () RFC822.SIZE 120".encode()
                body = f"Subject: Message {uid}\r\nFrom: sender@example.com\r\nDate: Tue, 01 Jan 2026 12:00:00 +0000\r\n\r\n".encode()
                rows.append((meta, body))
            return "OK", rows
        raise AssertionError(command)


class ImapEfficiencyTests(unittest.TestCase):
    def test_headers_are_batched_and_body_is_not_requested(self):
        fake = _FakeMailbox()
        client = FastImapClient()
        client._mailbox = fake
        client._account = Account(email="test@gmail.com", password="x")
        headers, total, more = client.fetch_headers_page("INBOX", 0, 50)
        self.assertEqual(len(headers), 50)
        self.assertEqual(total, 60)
        self.assertTrue(more)
        self.assertEqual(len(fake.fetch_calls), 1)
        self.assertIn("HEADER.FIELDS", fake.fetch_calls[0][1])
        self.assertNotIn("BODY.PEEK[]", fake.fetch_calls[0][1])

    def test_advanced_search_uses_server_criteria_and_paginates(self):
        fake = _FakeMailbox()
        client = FastImapClient()
        client._mailbox = fake
        client._account = Account(email="test@gmail.com", password="x")
        query = SearchQuery(sender="sender@example.com", since="2026-01-01", unread_only=True)
        headers, total, more = client.search_headers("INBOX", query, 0, 20)
        self.assertEqual(len(headers), 20)
        self.assertEqual(total, 60)
        self.assertTrue(more)
        criteria = build_search_criteria(query)
        self.assertIn(b"FROM", criteria)
        self.assertIn(b"01-Jan-2026", criteria)
        self.assertIn(b"UNSEEN", criteria)

    def test_advanced_search_rejects_invalid_dates(self):
        with self.assertRaises(MailError):
            build_search_criteria(SearchQuery(since="01/01/2026"))


@unittest.skipUnless(__import__("os").name == "nt", "DPAPI is Windows-only")
class StorageTests(unittest.TestCase):
    def test_password_round_trip_is_encrypted(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "accounts.json"
            store = AccountStore(path, legacy_path=None)
            store.save([Account(email="test@gmail.com", password="top-secret")])
            raw = path.read_text(encoding="utf-8")
            self.assertNotIn("top-secret", raw)
            loaded, migrated = store.load()
            self.assertFalse(migrated)
            self.assertEqual(loaded[0].password, "top-secret")

    def test_legacy_import_does_not_modify_legacy_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            legacy = root / "legacy.json"
            target = root / "zmail" / "accounts.json"
            legacy_payload = '[{"email":"old@gmail.com","password":"legacy-secret"}]'
            legacy.write_text(legacy_payload, encoding="utf-8")
            store = AccountStore(target, legacy_path=legacy)
            accounts, migrated = store.load()
            self.assertTrue(migrated)
            store.save(accounts)
            self.assertEqual(legacy.read_text(encoding="utf-8"), legacy_payload)
            self.assertNotIn("legacy-secret", target.read_text(encoding="utf-8"))

    def test_last_sync_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "accounts.json"
            store = AccountStore(path, legacy_path=None)
            store.save([Account(email="sync@gmail.com", password="x", last_sync="2026-09-26 15:30")])
            loaded, _migrated = store.load()
            self.assertEqual(loaded[0].last_sync, "2026-09-26 15:30")


if __name__ == "__main__":
    unittest.main()
