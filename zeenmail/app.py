from __future__ import annotations

import os
import queue
import re
import threading
import webbrowser
import ctypes
from collections import OrderedDict
from concurrent.futures import CancelledError, Future, ThreadPoolExecutor
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Any, Callable

import customtkinter as ctk
from tkinterweb import HtmlFrame

from . import __version__
from .help_content import HELP_TOPICS, TOPIC_ORDER, topic_for_email
from .imap_client import FastImapClient
from .models import Account, MessageAttachment, MessageDetail, MessageHeader, SearchQuery
from .rendering import RichTextParser, compact_plain_text, safe_email_document, safe_html_document
from .storage import APP_DIR, AccountStore, SettingsStore, StorageError


APP_NAME = "Zmail"
COLORS = {
    "root": "#080B12", "top": "#0B0F18", "side": "#0D1220", "card": "#111827",
    "card2": "#182235", "border": "#222E43", "text": "#CBD5E1", "text_soft": "#B3C0D1",
    "muted": "#718096", "primary": "#E2B23C", "primary_hover": "#F1C654",
    "primary_dim": "#302611", "on_primary": "#090C12", "green": "#20C997",
    "red": "#E05260", "red_hover": "#F06673",
    "blue": "#38BDF8", "row_alt": "#0C111B", "surface": "#090D15", "warning": "#F6B94A",
}

STRINGS = {
    "en": {
        "account_setup": "Account setup", "password_safe": "Your password stays encrypted on this Windows account",
        "display_name": "Display name", "email_address": "Email address", "password_app": "Password or app password",
        "custom_server": "Custom IMAP server (optional — automatic when blank)", "port": "Port", "save_account": "Save account",
        "cancel": "Cancel", "bulk_import": "Bulk import", "bulk_hint": "email:password    or    name,email,password",
        "import_accounts": "Import accounts", "workspace": "Inbox workspace",
        "tagline": "Fast, private and distraction-free", "offline": "OFFLINE", "connecting_state": "CONNECTING…",
        "online": "● ONLINE", "refresh": "Refresh", "load_more": "Load more", "open_html": "Full email view",
        "accounts": "Accounts", "available_mailboxes": "available mailboxes", "messages": "Messages",
        "loaded_view": "loaded in this view", "unread": "Unread", "attention": "need your attention",
        "fast_cache": "Fast cache", "reopen": "ready to reopen", "search": "Search sender, subject or date",
        "status": "STATUS", "sender": "SENDER", "subject": "SUBJECT", "date": "DATE", "size": "SIZE",
        "empty_inbox": "Your inbox will appear here\n\nSelect an account and connect",
        "no_match": "No messages match your search", "message_preview": "Message preview",
        "choose_email": "Choose an email to view its content", "select_message_here": "Select a message to read it here.",
        "save_html": "Save HTML", "copy_text": "Copy text", "add_account": "Add account",
        "edit": "Edit", "delete": "Delete", "connect_selected": "Connect selected account",
        "protected": "Protected locally", "windows_encryption": "Windows credential encryption",
        "no_accounts": "No accounts yet\n\nAdd an account to begin", "ready": "READY",
        "select_account": "Select an account first.", "delete_confirm": "Delete {email}?",
        "account_added": "ACCOUNT ADDED · credentials encrypted", "import_result": "Added {count} account(s).\nSkipped lines: {errors}",
        "request_failed": "REQUEST FAILED", "mail_error": "Zmail · Mail Error",
        "connecting": "CONNECTING · {email}", "connected": "CONNECTED · {server} · {loaded} of {total} loaded",
        "connect_first": "Connect an account first.", "refreshing": "REFRESHING · {folder}",
        "updated": "UPDATED · {loaded} of {total} messages", "all_loaded": "ALL MESSAGES ARE LOADED",
        "loading_page": "LOADING PAGE · {start}—{end}", "page_loaded": "PAGE LOADED · {loaded} of {total}",
        "read": "READ", "new": "● NEW", "message_cache": "MESSAGE READY · FAST CACHE",
        "loading_message": "LOADING MESSAGE · UID {uid}", "message_ready": "MESSAGE READY · {size}",
        "from": "FROM", "to": "TO", "html_fallback": "HTML message — use Open HTML.",
        "empty_message": "(Empty message)", "select_message_wait": "Select a message and wait for it to finish loading.",
        "save_html_title": "Zmail · Save HTML", "html_saved": "HTML SAVED",
        "select_message": "Select a message first.", "no_plain_text": "(No plain text body)", "text_copied": "TEXT COPIED",
        "invalid_login": "Enter a valid email and an app password.",
        "unknown_domain": "This provider is unknown. Enter the IMAP server manually.",
        "invalid_port": "The port number is invalid.", "language": "Language", "help": "Help & setup",
        "help_title": "Help center", "help_subtitle": "Guides, features and provider password setup",
        "check_provider": "Check your email provider", "email_placeholder": "name@example.com",
        "detect": "Detect settings", "detected_known": "Ready · {server}:993 · automatic settings",
        "detected_auto": "Custom domain · Zmail will try {server}:993 first",
        "official_guide": "Open official guide", "close": "Close", "password_help": "Which password should I use?",
        "html_viewer": "Full email", "open_external": "Open in browser", "attachments": "Attachments",
        "no_attachments": "This message has no downloadable attachments.", "save": "Save", "save_all": "Save all",
        "preview": "Preview", "attachment_saved": "Attachment saved", "unsafe_preview": "Save this file before opening it.",
        "advanced_search": "Advanced", "search_mail": "Advanced mail search", "contains": "Contains text",
        "sender_filter": "From address", "subject_filter": "Subject contains", "since": "Since date",
        "before": "Before date", "date_hint": "YYYY-MM-DD", "unread_only": "Unread messages only",
        "search_now": "Search server", "clear_search": "Clear search", "search_results": "SEARCH · {count} result(s)",
        "invalid_date": "Use YYYY-MM-DD for dates.", "test_connection": "Test connection",
        "testing_connection": "Testing secure IMAP connection…", "connection_ok": "Connected · {server} · {folders} folder(s)",
        "connection_failed": "Connection failed · {error}", "last_sync": "Last sync",
    },
    "ar": {
        "account_setup": "إعداد الحساب", "password_safe": "كلمة المرور مشفّرة ومحفوظة داخل حساب Windows فقط",
        "display_name": "اسم العرض", "email_address": "البريد الإلكتروني", "password_app": "كلمة المرور أو كلمة مرور التطبيق",
        "custom_server": "خادم IMAP مخصص (اختياري — اتركه فارغًا للاكتشاف)", "port": "المنفذ", "save_account": "حفظ الحساب",
        "cancel": "إلغاء", "bulk_import": "إضافة جماعية", "bulk_hint": "email:password    أو    name,email,password",
        "import_accounts": "استيراد الحسابات", "workspace": "مساحة البريد الوارد",
        "tagline": "سريع، خاص، وبدون تشتيت", "offline": "غير متصل", "connecting_state": "جارٍ الاتصال…",
        "online": "● متصل", "refresh": "تحديث", "load_more": "تحميل المزيد", "open_html": "عرض الرسالة كاملة",
        "accounts": "الحسابات", "available_mailboxes": "صناديق بريد متاحة", "messages": "الرسائل",
        "loaded_view": "محمّلة في العرض الحالي", "unread": "غير مقروءة", "attention": "تحتاج انتباهك",
        "fast_cache": "ذاكرة سريعة", "reopen": "جاهزة للفتح فورًا", "search": "ابحث بالمرسل أو العنوان أو التاريخ",
        "status": "الحالة", "sender": "المرسل", "subject": "العنوان", "date": "التاريخ", "size": "الحجم",
        "empty_inbox": "ستظهر رسائل البريد هنا\n\nاختر حسابًا ثم اضغط اتصال",
        "no_match": "لا توجد رسائل مطابقة للبحث", "message_preview": "معاينة الرسالة",
        "choose_email": "اختر رسالة لعرض محتواها", "select_message_here": "اختر رسالة لقراءتها هنا.",
        "save_html": "حفظ HTML", "copy_text": "نسخ النص", "add_account": "إضافة حساب",
        "edit": "تعديل", "delete": "حذف", "connect_selected": "الاتصال بالحساب المحدد",
        "protected": "محمي محليًا", "windows_encryption": "تشفير بيانات اعتماد Windows",
        "no_accounts": "لا توجد حسابات بعد\n\nأضف حسابًا للبدء", "ready": "جاهز",
        "select_account": "اختر حسابًا أولًا.", "delete_confirm": "هل تريد حذف {email}؟",
        "account_added": "تمت إضافة الحساب · بيانات الدخول مشفّرة", "import_result": "تمت إضافة {count} حساب.\nالأسطر المتخطاة: {errors}",
        "request_failed": "فشل الطلب", "mail_error": "Zmail · خطأ في البريد",
        "connecting": "جارٍ الاتصال · {email}", "connected": "تم الاتصال · {server} · تم تحميل {loaded} من {total}",
        "connect_first": "اتصل بحساب أولًا.", "refreshing": "جارٍ تحديث · {folder}",
        "updated": "تم التحديث · {loaded} من {total} رسالة", "all_loaded": "تم تحميل كل الرسائل",
        "loading_page": "جارٍ تحميل الرسائل · {start}—{end}", "page_loaded": "تم تحميل {loaded} من {total}",
        "read": "مقروءة", "new": "● جديدة", "message_cache": "الرسالة جاهزة · من الذاكرة السريعة",
        "loading_message": "جارٍ تحميل الرسالة · UID {uid}", "message_ready": "الرسالة جاهزة · {size}",
        "from": "من", "to": "إلى", "html_fallback": "رسالة HTML — استخدم زر فتح HTML.",
        "empty_message": "(رسالة فارغة)", "select_message_wait": "اختر رسالة وانتظر اكتمال تحميلها.",
        "save_html_title": "Zmail · حفظ HTML", "html_saved": "تم حفظ HTML",
        "select_message": "اختر رسالة أولًا.", "no_plain_text": "(لا يوجد نص عادي)", "text_copied": "تم نسخ النص",
        "invalid_login": "أدخل بريدًا صحيحًا وكلمة مرور التطبيق.",
        "unknown_domain": "مزود البريد غير معروف. أدخل خادم IMAP يدويًا.",
        "invalid_port": "رقم المنفذ غير صحيح.", "language": "اللغة", "help": "المساعدة والإعداد",
        "help_title": "مركز المساعدة", "help_subtitle": "شرح الاستخدام والمميزات وإعداد كلمة المرور لكل مزود",
        "check_provider": "تحقق من إعدادات بريدك", "email_placeholder": "name@example.com",
        "detect": "اكتشاف الإعدادات", "detected_known": "جاهز · {server}:993 · إعداد تلقائي",
        "detected_auto": "دومين مخصص · سيجرب Zmail الخادم {server}:993 أولًا",
        "official_guide": "فتح الدليل الرسمي", "close": "إغلاق", "password_help": "ما كلمة المرور المناسبة؟",
        "html_viewer": "الرسالة كاملة", "open_external": "فتح في المتصفح", "attachments": "المرفقات",
        "no_attachments": "لا تحتوي الرسالة على مرفقات قابلة للتنزيل.", "save": "حفظ", "save_all": "حفظ الكل",
        "preview": "معاينة", "attachment_saved": "تم حفظ المرفق", "unsafe_preview": "احفظ هذا الملف أولًا قبل فتحه.",
        "advanced_search": "بحث متقدم", "search_mail": "البحث المتقدم في البريد", "contains": "يحتوي على النص",
        "sender_filter": "عنوان المرسل", "subject_filter": "العنوان يحتوي على", "since": "من تاريخ",
        "before": "قبل تاريخ", "date_hint": "YYYY-MM-DD", "unread_only": "الرسائل غير المقروءة فقط",
        "search_now": "بحث على الخادم", "clear_search": "مسح البحث", "search_results": "بحث · {count} نتيجة",
        "invalid_date": "استخدم صيغة YYYY-MM-DD للتاريخ.", "test_connection": "اختبار الاتصال",
        "testing_connection": "جارٍ اختبار اتصال IMAP الآمن…", "connection_ok": "تم الاتصال · {server} · {folders} مجلد",
        "connection_failed": "فشل الاتصال · {error}", "last_sync": "آخر مزامنة",
    },
}

ctk.set_appearance_mode("dark")
# Cancel CustomTkinter's second DPI multiplier so the complete workspace stays
# inside the monitor at 125%/150% Windows scaling.
try:
    dpi_scale = ctypes.windll.shcore.GetScaleFactorForDevice(0) / 100 if os.name == "nt" else 1.0
except Exception:
    dpi_scale = 1.0
ctk.set_widget_scaling(1.0 / max(dpi_scale, 1.0))
ctk.set_window_scaling(1.0 / max(dpi_scale, 1.0))


def format_bytes(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.0f} KB"
    return f"{size / 1024 / 1024:.1f} MB"


def force_ltr(value: str) -> str:
    """Keep email-like content left-to-right inside an Arabic interface."""
    return f"\u200e{value}\u200e"


CONTROL_KEYCODES = {
    65: "a", 67: "c", 70: "f", 78: "n", 86: "v", 88: "x", 89: "y", 90: "z",
}
EDIT_VIRTUAL_EVENTS = {
    "a": "<<SelectAll>>", "c": "<<Copy>>", "v": "<<Paste>>",
    "x": "<<Cut>>", "y": "<<Redo>>", "z": "<<Undo>>",
}


def layout_independent_control_key(keycode: int, keysym: str) -> str | None:
    """Return the physical Ctrl shortcut when the active layout changed its keysym."""
    physical_key = CONTROL_KEYCODES.get(int(keycode))
    if not physical_key or str(keysym).casefold() == physical_key:
        return None
    return physical_key


def apply_dark_titlebar(window: tk.Misc) -> None:
    if os.name != "nt":
        return
    try:
        widget_hwnd = window.winfo_id()
        parent_hwnd = ctypes.windll.user32.GetParent(widget_hwnd)
        enabled = ctypes.c_int(1)
        caption = ctypes.c_int(0x00180F0B)  # #0B0F18 as Windows COLORREF
        text_color = ctypes.c_int(0x00E1D5CB)  # #CBD5E1 as Windows COLORREF
        border = ctypes.c_int(0x00432E22)  # #222E43 as Windows COLORREF
        # Tk can expose either the native top-level HWND or its child client
        # window depending on root/toplevel and scaling. Apply to both safely.
        for hwnd in {widget_hwnd, parent_hwnd}:
            if not hwnd:
                continue
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(enabled), 4)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 34, ctypes.byref(border), 4)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(caption), 4)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 36, ctypes.byref(text_color), 4)
    except Exception:
        pass


class AccountDialog(ctk.CTkToplevel):
    def __init__(self, master: tk.Misc, account: Account | None = None,
                 translator: Callable[..., str] | None = None, language: str = "en") -> None:
        super().__init__(master)
        self.t = translator or (lambda key: STRINGS["en"][key])
        self.language = language if language in {"en", "ar"} else "en"
        self.result: Account | None = None
        self.title(f"Zmail · {self.t('account_setup')}")
        self.configure(fg_color=COLORS["root"])
        self.geometry("680x720")
        self.minsize(640, 680)
        self.transient(master)
        self.grab_set()
        self.after(30, lambda: apply_dark_titlebar(self))

        source = account or Account(email="", password="")
        self.source_last_sync = source.last_sync
        self._test_result: tuple[bool, str] | None = None
        self.vars = {
            "name": tk.StringVar(value=source.name),
            "email": tk.StringVar(value=source.email),
            "password": tk.StringVar(value=source.password),
            "server": tk.StringVar(value=source.imap_server),
            "port": tk.StringVar(value=str(source.port)),
        }
        header = ctk.CTkFrame(self, fg_color=COLORS["card"], height=102, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text=self.t("account_setup"), text_color=COLORS["text"],
                     font=("Segoe UI", 21, "bold")).pack(anchor="w", padx=28, pady=(20, 2))
        ctk.CTkLabel(header, text=self.t("password_safe"),
                     text_color=COLORS["green"], font=("Segoe UI", 11)).pack(anchor="w", padx=28)

        form = ctk.CTkFrame(self, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=24, pady=18)
        rows = [
            (self.t("display_name"), "name", ""), (self.t("email_address"), "email", ""),
            (self.t("password_app"), "password", "•"), (self.t("custom_server"), "server", ""),
            (self.t("port"), "port", ""),
        ]
        first: ctk.CTkEntry | None = None
        for label, key, show in rows:
            ctk.CTkLabel(form, text=label, text_color=COLORS["muted"],
                         font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(9, 5))
            entry = ctk.CTkEntry(form, textvariable=self.vars[key], show=show, fg_color=COLORS["surface"],
                                 text_color=COLORS["text"], border_color=COLORS["border"], border_width=1,
                                 corner_radius=9, height=46, font=("Segoe UI", 13))
            entry.pack(fill="x")
            first = first or entry
        test_row = ctk.CTkFrame(form, fg_color="transparent")
        test_row.pack(fill="x", pady=(16, 0))
        self.test_button = self._button(
            test_row, self.t("test_connection"), self._test_connection,
            COLORS["primary_dim"], COLORS["primary"],
        )
        self.test_button.pack(side="left")
        self.test_status = ctk.CTkLabel(
            test_row, text="", text_color=COLORS["muted"],
            font=("Segoe UI", 11), anchor="w", justify="left",
        )
        self.test_status.pack(side="left", fill="x", expand=True, padx=(14, 0))
        actions = ctk.CTkFrame(form, fg_color="transparent")
        actions.pack(fill="x", pady=(16, 0))
        self._button(actions, self.t("save_account"), self._save, COLORS["primary"], COLORS["root"]).pack(side="right")
        self._button(actions, self.t("cancel"), self.destroy, COLORS["card2"], COLORS["text"]).pack(side="right", padx=8)
        self._button(actions, self.t("password_help"), self._open_password_help,
                     COLORS["primary_dim"], COLORS["primary"]).pack(side="left")
        self.bind("<Return>", lambda _e: self._save())
        self.bind("<Escape>", lambda _e: self.destroy())
        if first:
            first.focus_set()

    @staticmethod
    def _button(parent: tk.Misc, text: str, command: Callable[[], None], bg: str, fg: str) -> ctk.CTkButton:
        return ctk.CTkButton(parent, text=text, command=command, fg_color=bg, text_color=fg,
                             hover_color=COLORS["primary_hover"] if bg == COLORS["primary"] else COLORS["border"],
                             corner_radius=9, height=44, width=180, font=("Segoe UI", 12, "bold"))

    def _account_from_form(self) -> Account | None:
        email = self.vars["email"].get().strip()
        password = self.vars["password"].get()
        if "@" not in email or not password:
            messagebox.showerror("Zmail", self.t("invalid_login"), parent=self)
            return None
        server = self.vars["server"].get().strip()
        try:
            port = int(self.vars["port"].get())
            if not 1 <= port <= 65535:
                raise ValueError
        except ValueError:
            messagebox.showerror("Zmail", self.t("invalid_port"), parent=self)
            return None
        return Account(
            name=self.vars["name"].get(), email=email, password=password,
            imap_server=server, port=port, last_sync=self.source_last_sync,
        )

    def _save(self) -> None:
        self.result = self._account_from_form()
        if not self.result:
            return
        self.destroy()

    def _test_connection(self) -> None:
        account = self._account_from_form()
        if not account:
            return
        self.test_button.configure(state="disabled")
        self.test_status.configure(text=self.t("testing_connection"), text_color=COLORS["warning"])
        self._test_result = None

        def worker() -> None:
            client = FastImapClient(timeout=10)
            try:
                server = client.connect(account)
                folders = client.folders()
                self._test_result = (True, self.t("connection_ok", server=server, folders=len(folders)))
            except Exception as exc:
                self._test_result = (False, self.t("connection_failed", error=str(exc)))
            finally:
                client.disconnect()

        threading.Thread(target=worker, name="zmail-account-test", daemon=True).start()
        self.after(100, self._poll_connection_test)

    def _poll_connection_test(self) -> None:
        if self._test_result is None:
            self.after(100, self._poll_connection_test)
            return
        ok, message = self._test_result
        self.test_button.configure(state="normal")
        self.test_status.configure(text=message, text_color=COLORS["green"] if ok else COLORS["red"])

    def _open_password_help(self) -> None:
        dialog = HelpDialog(self, self.language, self.t, self.vars["email"].get().strip())
        self.wait_window(dialog)


class BulkDialog(ctk.CTkToplevel):
    def __init__(self, master: tk.Misc, translator: Callable[[str], str] | None = None) -> None:
        super().__init__(master)
        self.t = translator or (lambda key: STRINGS["en"][key])
        self.result = ""
        self.title(f"Zmail · {self.t('bulk_import')}")
        self.configure(fg_color=COLORS["root"])
        self.geometry("800x620")
        self.transient(master)
        self.grab_set()
        self.after(30, lambda: apply_dark_titlebar(self))
        ctk.CTkLabel(self, text=self.t("bulk_import"), text_color=COLORS["text"],
                     font=("Segoe UI", 21, "bold"), anchor="w").pack(fill="x", padx=26, pady=(20, 5))
        ctk.CTkLabel(self, text=self.t("bulk_hint"),
                     text_color=COLORS["primary"], font=("Segoe UI", 12)).pack(anchor="w", padx=26, pady=(4, 9))
        self.text = ctk.CTkTextbox(self, fg_color=COLORS["surface"], text_color=COLORS["text"],
                                   border_color=COLORS["border"], border_width=1, corner_radius=10,
                                   font=("Cascadia Mono", 12), undo=True)
        self.text.pack(fill="both", expand=True, padx=22, pady=(0, 14))
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=22, pady=(0, 18))
        AccountDialog._button(bar, self.t("import_accounts"), self._done, COLORS["primary"], COLORS["root"]).pack(side="right")
        AccountDialog._button(bar, self.t("cancel"), self.destroy, COLORS["card2"], COLORS["text"]).pack(side="right", padx=8)
        self.text.focus_set()

    def _done(self) -> None:
        self.result = self.text.get("1.0", "end").strip()
        self.destroy()


class SearchDialog(ctk.CTkToplevel):
    def __init__(self, master: tk.Misc, translator: Callable[..., str], current: SearchQuery | None = None) -> None:
        super().__init__(master)
        self.t = translator
        self.result: SearchQuery | None = None
        current = current or SearchQuery()
        self.title(f"Zmail · {self.t('search_mail')}")
        self.configure(fg_color=COLORS["root"])
        self.geometry("660x650")
        self.minsize(620, 610)
        self.transient(master)
        self.grab_set()
        self.after(30, lambda: apply_dark_titlebar(self))

        ctk.CTkLabel(
            self, text=self.t("search_mail"), text_color=COLORS["text"],
            font=("Segoe UI", 23, "bold"), anchor="w",
        ).pack(fill="x", padx=28, pady=(22, 8))
        form = ctk.CTkFrame(self, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=28, pady=(0, 20))
        self.vars = {
            "text": tk.StringVar(value=current.text),
            "sender": tk.StringVar(value=current.sender),
            "subject": tk.StringVar(value=current.subject),
            "since": tk.StringVar(value=current.since),
            "before": tk.StringVar(value=current.before),
        }
        rows = [
            ("contains", "text", ""), ("sender_filter", "sender", "name@example.com"),
            ("subject_filter", "subject", ""), ("since", "since", self.t("date_hint")),
            ("before", "before", self.t("date_hint")),
        ]
        for label_key, variable, placeholder in rows:
            ctk.CTkLabel(
                form, text=self.t(label_key), text_color=COLORS["muted"],
                font=("Segoe UI", 11, "bold"), anchor="w",
            ).pack(fill="x", pady=(10, 5))
            ctk.CTkEntry(
                form, textvariable=self.vars[variable], placeholder_text=placeholder,
                fg_color=COLORS["surface"], text_color=COLORS["text"],
                border_color=COLORS["border"], corner_radius=9, height=44,
                font=("Segoe UI", 12), justify="left",
            ).pack(fill="x")
        self.unread_var = tk.BooleanVar(value=current.unread_only)
        ctk.CTkCheckBox(
            form, text=self.t("unread_only"), variable=self.unread_var,
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            border_color=COLORS["border"], text_color=COLORS["text_soft"],
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor="w", pady=(18, 10))
        actions = ctk.CTkFrame(form, fg_color="transparent")
        actions.pack(fill="x", pady=(14, 0))
        AccountDialog._button(actions, self.t("search_now"), self._done, COLORS["primary"], COLORS["root"]).pack(side="right")
        AccountDialog._button(actions, self.t("cancel"), self.destroy, COLORS["card2"], COLORS["text"]).pack(side="right", padx=8)
        AccountDialog._button(actions, self.t("clear_search"), self._clear, COLORS["primary_dim"], COLORS["primary"]).pack(side="left")
        self.bind("<Return>", lambda _event: self._done())
        self.bind("<Escape>", lambda _event: self.destroy())

    def _query(self) -> SearchQuery:
        return SearchQuery(
            text=self.vars["text"].get().strip(), sender=self.vars["sender"].get().strip(),
            subject=self.vars["subject"].get().strip(), since=self.vars["since"].get().strip(),
            before=self.vars["before"].get().strip(), unread_only=bool(self.unread_var.get()),
        )

    def _done(self) -> None:
        query = self._query()
        for value in (query.since, query.before):
            if value:
                try:
                    datetime.strptime(value, "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror("Zmail", self.t("invalid_date"), parent=self)
                    return
        self.result = query
        self.destroy()

    def _clear(self) -> None:
        self.result = SearchQuery()
        self.destroy()


def safe_attachment_filename(value: str, fallback: str = "attachment") -> str:
    name = Path(value or fallback).name.strip().rstrip(". ")
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name)
    if not name:
        name = fallback
    reserved = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}
    if Path(name).stem.upper() in reserved:
        name = f"_{name}"
    return name[:180]


class AttachmentDialog(ctk.CTkToplevel):
    SAFE_PREVIEW_TYPES = {"application/pdf", "text/plain", "text/csv"}

    def __init__(self, master: tk.Misc, attachments: tuple[MessageAttachment, ...],
                 translator: Callable[..., str]) -> None:
        super().__init__(master)
        self.t = translator
        self.attachments = tuple(item for item in attachments if not item.inline)
        self.title(f"Zmail · {self.t('attachments')}")
        self.configure(fg_color=COLORS["root"])
        self.geometry("820x560")
        self.minsize(700, 480)
        self.transient(master)
        self.after(30, lambda: apply_dark_titlebar(self))

        header = ctk.CTkFrame(self, fg_color=COLORS["card"], height=82, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(
            header, text=f"{self.t('attachments')} · {len(self.attachments)}",
            text_color=COLORS["text"], font=("Segoe UI", 22, "bold"),
        ).pack(side="left", padx=26)
        if self.attachments:
            AccountDialog._button(
                header, self.t("save_all"), self._save_all, COLORS["primary"], COLORS["root"],
            ).pack(side="right", padx=22, pady=18)

        listing = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["surface"], corner_radius=12,
            scrollbar_button_color=COLORS["border"], scrollbar_button_hover_color=COLORS["primary"],
        )
        listing.pack(fill="both", expand=True, padx=20, pady=20)
        listing.grid_columnconfigure(0, weight=1)
        if not self.attachments:
            ctk.CTkLabel(
                listing, text=self.t("no_attachments"), text_color=COLORS["muted"],
                font=("Segoe UI", 13),
            ).grid(row=0, column=0, pady=80)
        for row, item in enumerate(self.attachments):
            card = ctk.CTkFrame(
                listing, fg_color=COLORS["card"], corner_radius=10,
                border_width=1, border_color=COLORS["border"],
            )
            card.grid(row=row, column=0, sticky="ew", padx=4, pady=6)
            card.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(
                card, text=force_ltr(item.filename), text_color=COLORS["text"],
                font=("Segoe UI", 12, "bold"), anchor="w",
            ).grid(row=0, column=0, sticky="ew", padx=16, pady=(11, 1))
            ctk.CTkLabel(
                card, text=f"{item.content_type}  ·  {format_bytes(item.size)}",
                text_color=COLORS["muted"], font=("Segoe UI", 10), anchor="w",
            ).grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 11))
            AccountDialog._button(
                card, self.t("save"), lambda selected=item: self._save_one(selected),
                COLORS["primary_dim"], COLORS["primary"],
            ).grid(row=0, column=2, rowspan=2, padx=(6, 12), pady=10)
            preview = AccountDialog._button(
                card, self.t("preview"), lambda selected=item: self._preview(selected),
                COLORS["card2"], COLORS["text_soft"],
            )
            preview.grid(row=0, column=1, rowspan=2, padx=6, pady=10)
            if not self._can_preview(item):
                preview.configure(state="disabled")

    @classmethod
    def _can_preview(cls, item: MessageAttachment) -> bool:
        return item.content_type.startswith("image/") or item.content_type in cls.SAFE_PREVIEW_TYPES

    @staticmethod
    def _unique_path(folder: Path, filename: str) -> Path:
        target = folder / safe_attachment_filename(filename)
        counter = 2
        while target.exists():
            target = folder / f"{Path(filename).stem} ({counter}){Path(filename).suffix}"
            counter += 1
        return target

    def _save_one(self, item: MessageAttachment) -> None:
        path = filedialog.asksaveasfilename(
            parent=self, initialfile=safe_attachment_filename(item.filename),
            filetypes=[("All files", "*.*")],
        )
        if path:
            Path(path).write_bytes(item.data)
            messagebox.showinfo("Zmail", self.t("attachment_saved"), parent=self)

    def _save_all(self) -> None:
        selected = filedialog.askdirectory(parent=self)
        if not selected:
            return
        folder = Path(selected)
        for item in self.attachments:
            self._unique_path(folder, item.filename).write_bytes(item.data)
        messagebox.showinfo("Zmail", self.t("attachment_saved"), parent=self)

    def _preview(self, item: MessageAttachment) -> None:
        if not self._can_preview(item):
            messagebox.showwarning("Zmail", self.t("unsafe_preview"), parent=self)
            return
        folder = APP_DIR / "attachment-preview"
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / safe_attachment_filename(item.filename)
        target.write_bytes(item.data)
        if os.name == "nt":
            os.startfile(target)  # type: ignore[attr-defined]
        else:
            webbrowser.open(target.as_uri())


class HtmlViewerDialog(ctk.CTkToplevel):
    def __init__(self, master: tk.Misc, document: str, title: str,
                 translator: Callable[..., str]) -> None:
        super().__init__(master)
        self.document = document
        self.message_title = title
        self.t = translator
        self.title(f"Zmail · {self.t('html_viewer')}")
        self.configure(fg_color=COLORS["root"])
        self.geometry("1240x820")
        self.minsize(900, 650)
        self.transient(master)
        self.after(30, lambda: apply_dark_titlebar(self))

        toolbar = ctk.CTkFrame(self, fg_color=COLORS["card"], height=68, corner_radius=0)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)
        ctk.CTkLabel(
            toolbar, text=title or self.t("html_viewer"), text_color=COLORS["text"],
            font=("Segoe UI", 15, "bold"), anchor="w",
        ).pack(side="left", fill="x", expand=True, padx=20)
        AccountDialog._button(
            toolbar, self.t("open_external"), self._open_external,
            COLORS["card2"], COLORS["text_soft"],
        ).pack(side="right", padx=(6, 16), pady=12)
        AccountDialog._button(
            toolbar, self.t("close"), self.destroy, COLORS["primary_dim"], COLORS["primary"],
        ).pack(side="right", pady=12)

        host = tk.Frame(self, bg="#FFFFFF", bd=0, highlightthickness=0)
        host.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.viewer = HtmlFrame(
            host, messages_enabled=False, images_enabled=True, stylesheets_enabled=True,
            forms_enabled=False, objects_enabled=False, javascript_enabled=False,
            threading_enabled=True, selection_enabled=True, caches_enabled=True,
            on_link_click=self._open_link,
        )
        self.viewer.pack(fill="both", expand=True)
        self.after(50, lambda: self.viewer.load_html(self.document))
        self.bind("<Escape>", lambda _event: self.destroy())

    @staticmethod
    def _open_link(url: str) -> None:
        if str(url).startswith(("http://", "https://", "mailto:")):
            webbrowser.open(str(url))

    def _open_external(self) -> None:
        folder = APP_DIR / "preview"
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "zmail-preview.html"
        path.write_text(self.document, encoding="utf-8")
        if os.name == "nt":
            os.startfile(path)  # type: ignore[attr-defined]
        else:
            webbrowser.open(path.as_uri())


class HelpDialog(ctk.CTkToplevel):
    def __init__(self, master: tk.Misc, language: str, translator: Callable[..., str],
                 initial_email: str = "") -> None:
        super().__init__(master)
        self.language = language if language in {"en", "ar"} else "en"
        self.t = translator
        self.current_topic = "start"
        self.topic_buttons: dict[str, ctk.CTkButton] = {}
        self.title(f"Zmail · {self.t('help_title')}")
        self.configure(fg_color=COLORS["root"])
        self.geometry("1100x780")
        self.minsize(900, 650)
        self.transient(master)
        self.grab_set()
        self.after(30, lambda: apply_dark_titlebar(self))
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color=COLORS["card"], height=100, corner_radius=0)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.grid_propagate(False)
        ctk.CTkLabel(header, text=self.t("help_title"), text_color=COLORS["text"],
                     font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=28, pady=(18, 2))
        ctk.CTkLabel(header, text=self.t("help_subtitle"), text_color=COLORS["muted"],
                     font=("Segoe UI", 11)).pack(anchor="w", padx=28)

        topics = ctk.CTkFrame(self, fg_color=COLORS["side"], width=250, corner_radius=0)
        topics.grid(row=1, column=0, sticky="nsew")
        topics.grid_propagate(False)
        topics.grid_columnconfigure(0, weight=1)
        for row, key in enumerate(TOPIC_ORDER):
            topic = HELP_TOPICS[key]
            button = ctk.CTkButton(
                topics, text=topic["title"][self.language], anchor="e" if self.language == "ar" else "w",
                command=lambda selected=key: self.show_topic(selected),
                fg_color="transparent", hover_color=COLORS["card2"], text_color=COLORS["text_soft"],
                border_width=1, border_color=COLORS["border"], corner_radius=9, height=46,
                font=("Segoe UI", 12, "bold"),
            )
            button.grid(row=row, column=0, sticky="ew", padx=14, pady=(12 if row == 0 else 0, 7))
            self.topic_buttons[key] = button

        content = ctk.CTkFrame(self, fg_color=COLORS["root"], corner_radius=0)
        content.grid(row=1, column=1, sticky="nsew", padx=24, pady=18)
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(content, text=self.t("check_provider"), text_color=COLORS["text_soft"],
                     font=("Segoe UI", 12, "bold"), anchor="w").grid(row=0, column=0, sticky="ew")
        detector = ctk.CTkFrame(content, fg_color="transparent")
        detector.grid(row=1, column=0, sticky="ew", pady=(7, 7))
        detector.grid_columnconfigure(0, weight=1)
        self.email_entry = ctk.CTkEntry(
            detector, placeholder_text=self.t("email_placeholder"), fg_color=COLORS["surface"],
            text_color=COLORS["text"], border_color=COLORS["border"], corner_radius=9, height=44,
            font=("Segoe UI", 12), justify="left",
        )
        self.email_entry.grid(row=0, column=0, sticky="ew", padx=(0, 9))
        if initial_email:
            self.email_entry.insert(0, force_ltr(initial_email))
        ctk.CTkButton(
            detector, text=self.t("detect"), command=self.detect_provider,
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            text_color=COLORS["on_primary"], corner_radius=9, width=165, height=44,
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=1)
        self.detected_label = ctk.CTkLabel(
            content, text="", text_color=COLORS["green"], font=("Segoe UI", 11, "bold"),
            anchor="e" if self.language == "ar" else "w",
        )
        self.detected_label.grid(row=2, column=0, sticky="ew", pady=(0, 7))

        self.body = ctk.CTkTextbox(
            content, fg_color=COLORS["surface"], text_color=COLORS["text_soft"],
            border_color=COLORS["border"], border_width=1, corner_radius=12,
            font=("Segoe UI", 13), wrap="word", spacing1=4, spacing3=6,
            scrollbar_button_color=COLORS["border"], scrollbar_button_hover_color=COLORS["primary"],
        )
        self.body.grid(row=3, column=0, sticky="nsew")

        footer = ctk.CTkFrame(content, fg_color="transparent")
        footer.grid(row=4, column=0, sticky="ew", pady=(12, 0))
        self.official_button = ctk.CTkButton(
            footer, text=self.t("official_guide"), command=self.open_official,
            fg_color=COLORS["primary_dim"], hover_color=COLORS["border"],
            text_color=COLORS["primary"], corner_radius=9, height=44,
            font=("Segoe UI", 12, "bold"),
        )
        self.official_button.pack(side="left")
        ctk.CTkButton(
            footer, text=self.t("close"), command=self.destroy,
            fg_color=COLORS["card2"], hover_color=COLORS["border"],
            text_color=COLORS["text_soft"], corner_radius=9, height=44, width=125,
            font=("Segoe UI", 12, "bold"),
        ).pack(side="right")
        self.bind("<Escape>", lambda _event: self.destroy())
        self.email_entry.bind("<Return>", lambda _event: self.detect_provider())
        self.show_topic("start")
        if initial_email:
            self.detect_provider()

    def show_topic(self, key: str) -> None:
        if key not in HELP_TOPICS:
            return
        self.current_topic = key
        for topic_key, button in self.topic_buttons.items():
            active = topic_key == key
            button.configure(
                fg_color=COLORS["primary_dim"] if active else "transparent",
                border_color=COLORS["primary"] if active else COLORS["border"],
                text_color=COLORS["primary"] if active else COLORS["text_soft"],
            )
        topic = HELP_TOPICS[key]
        heading = topic["title"][self.language]
        summary = topic["summary"][self.language]
        text = f"{heading}\n{summary}\n\n{topic['body'][self.language]}"
        self.body.configure(state="normal")
        self.body.delete("1.0", "end")
        tag = "rtl" if self.language == "ar" else "ltr"
        self.body._textbox.tag_configure("rtl", justify="right", rmargin=10)
        self.body._textbox.tag_configure("ltr", justify="left", lmargin1=4, lmargin2=4)
        self.body.insert("1.0", text, tag)
        self.body.configure(state="disabled")
        self.body._textbox.yview_moveto(0)
        state = "normal" if topic.get("url") else "disabled"
        self.official_button.configure(state=state)

    def detect_provider(self) -> None:
        email = self.email_entry.get().replace("\u200e", "").strip()
        key, server, known = topic_for_email(email)
        if not server:
            self.detected_label.configure(text=self.t("email_placeholder"), text_color=COLORS["red"])
            return
        message_key = "detected_known" if known else "detected_auto"
        self.detected_label.configure(text=self.t(message_key, server=server), text_color=COLORS["green"])
        self.show_topic(key)

    def open_official(self) -> None:
        url = str(HELP_TOPICS[self.current_topic].get("url", ""))
        if url:
            webbrowser.open(url)


class ZmailApp(ctk.CTk):
    PAGE_SIZE_MIN = 20
    CACHE_SIZE = 40
    CACHE_BYTES_MAX = 64 * 1024 * 1024

    def _t(self, key: str, **values: Any) -> str:
        text = STRINGS[self.language].get(key, STRINGS["en"].get(key, key))
        return text.format(**values) if values else text

    def __init__(self) -> None:
        super().__init__()
        self.title(f"{APP_NAME} · Professional Mail Workspace")
        self.configure(fg_color=COLORS["root"])
        self.minsize(1180, 760)

        self.settings_store = SettingsStore()
        self.settings = self.settings_store.load()
        saved_language = str(self.settings.get("language", "en")).lower()
        self.language = saved_language if saved_language in STRINGS else "en"
        self.geometry(str(self.settings.get("window_geometry", "1440x860")))
        self.account_store = AccountStore()
        try:
            self.accounts, migrated = self.account_store.load()
            if migrated and self.accounts:
                self.account_store.save(self.accounts)
        except StorageError as exc:
            self.accounts = []
            self.after(200, lambda: messagebox.showerror("Zmail · Storage", str(exc)))

        self.client = FastImapClient(timeout=int(self.settings.get("timeout", 15)))
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="zmail-imap")
        self.results: queue.Queue[tuple[Any, ...]] = queue.Queue()
        self.futures: dict[str, Future[Any]] = {}
        self.tokens: dict[str, int] = {}
        self.active_jobs = 0
        self.headers: list[MessageHeader] = []
        self.header_by_uid: dict[str, MessageHeader] = {}
        self.total_messages = 0
        self.has_more = False
        self.connected_account: Account | None = None
        self.selected_detail: MessageDetail | None = None
        self.cache: OrderedDict[tuple[str, str, str], MessageDetail] = OrderedDict()
        self.server_search: SearchQuery | None = None
        self.search_after: str | None = None
        self.message_after: str | None = None
        self.selected_account_index: int | None = 0 if self.accounts else None

        self.folder_var = tk.StringVar(value="INBOX")
        self.search_var = tk.StringVar()
        self.status_var = tk.StringVar(value=self._t("ready"))
        self.connection_state = "offline"
        self.connection_var = tk.StringVar(value=self._t("offline"))
        self._setup_styles()
        self._build_ui()
        self._refresh_account_list()
        self.after(50, self._apply_dark_titlebar)
        self.protocol("WM_DELETE_WINDOW", self._close)
        self.bind_all("<F5>", lambda _e: self.refresh())
        self.bind_all("<Control-f>", lambda _e: self.search_entry.focus_set())
        self.bind_all("<Control-n>", lambda _e: self.add_account())
        self.bind_all("<Control-KeyPress>", self._handle_layout_independent_control, add="+")
        self.after(50, self._poll_results)

    def _handle_layout_independent_control(self, event: tk.Event[Any]) -> str | None:
        key = layout_independent_control_key(event.keycode, event.keysym)
        if key is None:
            return None
        if key == "f":
            self.search_entry.focus_set()
        elif key == "n":
            self.add_account()
        else:
            virtual_event = EDIT_VIRTUAL_EVENTS.get(key)
            if virtual_event:
                try:
                    event.widget.event_generate(virtual_event)
                except tk.TclError:
                    return None
        return "break"

    def _apply_dark_titlebar(self) -> None:
        apply_dark_titlebar(self)

    def _setup_styles(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Z.Treeview", background=COLORS["surface"], fieldbackground=COLORS["surface"],
                        foreground=COLORS["text_soft"], rowheight=48, borderwidth=0, relief="flat",
                        lightcolor=COLORS["surface"], darkcolor=COLORS["surface"], bordercolor=COLORS["surface"],
                        font=("Segoe UI", 12))
        style.layout("Z.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        style.configure("Z.Treeview.Heading", background=COLORS["card"], foreground=COLORS["muted"],
                        relief="flat", borderwidth=0, padding=(12, 13), font=("Segoe UI", 11, "bold"),
                        lightcolor=COLORS["card"], darkcolor=COLORS["card"], bordercolor=COLORS["card"])
        style.map("Z.Treeview", background=[("selected", COLORS["primary_dim"])],
                  foreground=[("selected", COLORS["text"])])
        style.map("Z.Treeview.Heading", background=[("active", COLORS["card2"])],
                  foreground=[("active", COLORS["text"])])

    @staticmethod
    def _btn(parent: tk.Misc, text: str, command: Callable[[], None], kind: str = "main", width: int = 0) -> ctk.CTkButton:
        palette = {
            "main": (COLORS["primary"], COLORS["on_primary"]), "dark": (COLORS["card2"], COLORS["text_soft"]),
            "danger": (COLORS["red"], COLORS["text"]), "ghost": ("transparent", COLORS["muted"]),
        }
        hover = {"main": COLORS["primary_hover"], "dark": COLORS["border"],
                 "danger": COLORS["red_hover"], "ghost": COLORS["card2"]}
        bg, fg = palette[kind]
        return ctk.CTkButton(parent, text=text, command=command, fg_color=bg, hover_color=hover[kind],
                             text_color=fg, corner_radius=9, height=44,
                             width=width if width else 130, font=("Segoe UI", 12, "bold"))

    def _build_ui(self) -> None:
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build_sidebar()
        self._build_workspace()

    def _change_language(self, selection: str) -> None:
        language = "ar" if selection == "العربية" else "en"
        if language == self.language:
            return
        self.language = language
        self.settings["language"] = language
        try:
            self.settings_store.save(self.settings)
        except Exception:
            pass
        self.connection_var.set(self._t(self.connection_state))
        self.status_var.set(self._t("ready"))
        for child in self.winfo_children():
            child.destroy()
        self._setup_styles()
        self._build_ui()
        self._refresh_account_list()
        self._render_headers()
        if self.selected_detail:
            self._render_message(self.selected_detail)
        if self.active_jobs:
            self.progress.start()

    def _build_sidebar(self) -> None:
        side = ctk.CTkFrame(self, fg_color=COLORS["side"], width=292, corner_radius=0,
                            border_width=0)
        side.grid(row=0, column=0, sticky="nsw")
        side.grid_propagate(False)
        side.grid_rowconfigure(2, weight=1)
        side.grid_columnconfigure(0, weight=1)

        brand = ctk.CTkFrame(side, fg_color="transparent", height=158, corner_radius=0)
        brand.grid(row=0, column=0, sticky="ew", padx=22, pady=(0, 4))
        brand.grid_propagate(False)
        name = ctk.CTkFrame(brand, fg_color="transparent")
        name.pack(side="left", pady=27)
        ctk.CTkLabel(name, text="Zmail", text_color=COLORS["text"],
                     font=("Segoe UI", 23, "bold")).pack(anchor="w")
        ctk.CTkLabel(name, text=f"{self._t('tagline')}  ·  {__version__}", text_color=COLORS["muted"],
                     font=("Segoe UI", 10)).pack(anchor="w", pady=(1, 0))
        self.language_control = ctk.CTkSegmentedButton(
            name, values=["EN", "العربية"], command=self._change_language,
            fg_color=COLORS["card"], selected_color=COLORS["primary_dim"],
            selected_hover_color=COLORS["border"], unselected_color=COLORS["card"],
            unselected_hover_color=COLORS["card2"], text_color=COLORS["primary"],
            corner_radius=9, height=36, width=175, font=("Segoe UI", 11, "bold"),
        )
        self.language_control.pack(anchor="w", pady=(10, 0))
        self.language_control.set("العربية" if self.language == "ar" else "EN")

        section = ctk.CTkFrame(side, fg_color="transparent")
        section.grid(row=1, column=0, sticky="ew", padx=20, pady=(8, 10))
        ctk.CTkLabel(section, text=self._t("accounts"), text_color=COLORS["muted"],
                     font=("Segoe UI", 11, "bold")).pack(side="left")
        self.account_count_label = ctk.CTkLabel(section, text="0", fg_color=COLORS["card2"],
                                                 text_color=COLORS["primary"], corner_radius=8,
                                                 width=32, height=28, font=("Segoe UI", 10, "bold"))
        self.account_count_label.pack(side="right")

        self.account_list = ctk.CTkScrollableFrame(
            side, fg_color=COLORS["surface"], corner_radius=14, border_width=0,
            border_color=COLORS["border"], scrollbar_fg_color=COLORS["surface"],
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["primary"])
        self.account_list.grid(row=2, column=0, sticky="nsew", padx=14)
        self.account_list.grid_columnconfigure(0, weight=1)
        self.account_buttons: list[ctk.CTkButton] = []

        actions = ctk.CTkFrame(side, fg_color="transparent")
        actions.grid(row=3, column=0, sticky="ew", padx=14, pady=12)
        actions.grid_columnconfigure(0, weight=1)
        actions.grid_columnconfigure(1, weight=1)
        self._btn(actions, self._t("add_account"), self.add_account, "main").grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self._btn(actions, self._t("bulk_import"), self.bulk_add, "dark").grid(row=0, column=1, sticky="ew", padx=(4, 0))
        self._btn(actions, self._t("edit"), self.edit_account, "dark").grid(row=1, column=0, sticky="ew", padx=(0, 4), pady=(8, 0))
        self._btn(actions, self._t("delete"), self.delete_account, "danger").grid(row=1, column=1, sticky="ew", padx=(4, 0), pady=(8, 0))
        self._btn(actions, self._t("connect_selected"), self.connect_selected, "main").grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        self._btn(actions, self._t("help"), self.open_help, "dark").grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(8, 0))

        secure = ctk.CTkFrame(side, fg_color="#0E2424", corner_radius=12,
                              border_width=1, border_color="#153B39")
        secure.grid(row=4, column=0, sticky="ew", padx=14, pady=(0, 14))
        ctk.CTkLabel(secure, text="●", text_color=COLORS["green"],
                     font=("Segoe UI", 13, "bold")).pack(side="left", padx=(13, 8), pady=12)
        secure_text = ctk.CTkFrame(secure, fg_color="transparent")
        secure_text.pack(side="left", pady=9)
        ctk.CTkLabel(secure_text, text=self._t("protected"), text_color=COLORS["text_soft"],
                     font=("Segoe UI", 11, "bold")).pack(anchor="w")
        ctk.CTkLabel(secure_text, text=self._t("windows_encryption"), text_color=COLORS["muted"],
                     font=("Segoe UI", 10)).pack(anchor="w")

    def _build_workspace(self) -> None:
        main = ctk.CTkFrame(self, fg_color=COLORS["root"], corner_radius=0)
        main.grid(row=0, column=1, sticky="nsew")
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(3, weight=1)

        top = ctk.CTkFrame(main, fg_color="transparent", height=100, corner_radius=0)
        top.grid(row=0, column=0, sticky="ew", padx=30)
        top.grid_propagate(False)
        heading = ctk.CTkFrame(top, fg_color="transparent")
        heading.pack(side="left", pady=18)
        ctk.CTkLabel(heading, text=self._t("workspace"), text_color=COLORS["text"],
                     font=("Segoe UI", 23, "bold")).pack(anchor="w")
        ctk.CTkLabel(heading, text=self._t("tagline"), text_color=COLORS["muted"],
                     font=("Segoe UI", 11)).pack(anchor="w", pady=(1, 0))
        self.connection_label = ctk.CTkLabel(top, textvariable=self.connection_var, fg_color=COLORS["card"],
                                             text_color=COLORS["muted"], corner_radius=12,
                                             height=32, font=("Segoe UI", 10, "bold"))
        self.connection_label.pack(side="left", padx=18)
        self._btn(top, self._t("refresh"), self.refresh, "main", 125).pack(side="right", pady=28)
        self._btn(top, self._t("load_more"), self.load_more, "dark", 125).pack(side="right", padx=8, pady=28)
        self._btn(top, self._t("open_html"), self.open_browser, "dark", 125).pack(side="right", pady=28)

        cards = ctk.CTkFrame(main, fg_color="transparent")
        cards.grid(row=1, column=0, sticky="ew", padx=30, pady=(0, 18))
        for col in range(4):
            cards.grid_columnconfigure(col, weight=1)
        self.metric_values: dict[str, ctk.CTkLabel] = {}
        metrics = [
            ("accounts", self._t("accounts"), self._t("available_mailboxes"), COLORS["primary"]),
            ("loaded", self._t("messages"), self._t("loaded_view"), COLORS["blue"]),
            ("unread", self._t("unread"), self._t("attention"), COLORS["green"]),
            ("cache", self._t("fast_cache"), self._t("reopen"), COLORS["warning"]),
        ]
        for col, (key, label, note, color) in enumerate(metrics):
            card = ctk.CTkFrame(cards, fg_color=COLORS["card"], corner_radius=14,
                                border_width=1, border_color=COLORS["border"], height=116)
            card.grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 6, 0 if col == 3 else 6))
            card.grid_propagate(False)
            value = ctk.CTkLabel(card, text="0", text_color=color, font=("Segoe UI", 27, "bold"))
            value.pack(anchor="w", padx=18, pady=(11, 0))
            ctk.CTkLabel(card, text=label, text_color=COLORS["text_soft"],
                         font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=18)
            ctk.CTkLabel(card, text=note, text_color=COLORS["muted"],
                         font=("Segoe UI", 10)).pack(anchor="w", padx=18, pady=(0, 8))
            self.metric_values[key] = value

        controls = ctk.CTkFrame(main, fg_color="transparent")
        controls.grid(row=2, column=0, sticky="ew", padx=30, pady=(0, 11))
        ctk.CTkLabel(controls, text=self._t("messages"), text_color=COLORS["text"],
                     font=("Segoe UI", 17, "bold")).pack(side="left")
        self.folder_combo = ctk.CTkComboBox(
            controls, variable=self.folder_var, values=["INBOX"], width=205, height=42,
            fg_color=COLORS["card"], button_color=COLORS["card2"], button_hover_color=COLORS["primary"],
            border_color=COLORS["border"], text_color=COLORS["text_soft"], dropdown_fg_color=COLORS["card"],
            dropdown_text_color=COLORS["text_soft"], dropdown_hover_color=COLORS["primary_dim"],
            corner_radius=10, font=("Segoe UI", 12), command=lambda _value: self.refresh())
        self.folder_combo.pack(side="left", padx=(18, 0))
        self.search_entry = ctk.CTkEntry(
            controls, textvariable=self.search_var, width=275, height=42,
            placeholder_text=self._t("search"), placeholder_text_color=COLORS["muted"],
            fg_color=COLORS["card"], text_color=COLORS["text_soft"], border_color=COLORS["border"],
            border_width=1, corner_radius=10, font=("Segoe UI", 12))
        self.search_entry.pack(side="right")
        self.search_entry.bind("<KeyRelease>", self._schedule_filter)
        self._btn(
            controls, self._t("advanced_search"), self.open_advanced_search, "dark", 150,
        ).pack(side="right", padx=(0, 8))

        pane = tk.PanedWindow(main, orient="vertical", bg=COLORS["root"], sashwidth=8,
                              sashrelief="flat", relief="flat", bd=0, opaqueresize=True)
        pane.grid(row=3, column=0, sticky="nsew", padx=30)
        table_frame = ctk.CTkFrame(pane, fg_color=COLORS["surface"], corner_radius=14,
                                   border_width=1, border_color=COLORS["border"])
        preview_frame = ctk.CTkFrame(pane, fg_color=COLORS["card"], corner_radius=14,
                                     border_width=1, border_color=COLORS["border"])
        pane.add(table_frame, minsize=230, stretch="always")
        pane.add(preview_frame, minsize=190, stretch="always")

        columns = ("status", "from", "subject", "date", "size")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", style="Z.Treeview", selectmode="browse")
        labels = {"status": self._t("status"), "from": self._t("sender"), "subject": self._t("subject"),
                  "date": self._t("date"), "size": self._t("size")}
        widths = {"status": 90, "from": 250, "subject": 520, "date": 165, "size": 90}
        for col in columns:
            self.tree.heading(col, text=labels[col])
            self.tree.column(col, width=widths[col], minwidth=60, anchor="w", stretch=col in {"from", "subject"})
        scrollbar = ctk.CTkScrollbar(table_frame, command=self.tree.yview, width=12,
                                     button_color=COLORS["card2"], button_hover_color=COLORS["primary"])
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 2), pady=10)
        scrollbar.pack(side="right", fill="y", padx=(2, 8), pady=12)
        self.tree.tag_configure("alt", background=COLORS["row_alt"])
        self.tree.tag_configure("unread", foreground=COLORS["blue"])
        self.tree.bind("<<TreeviewSelect>>", self._schedule_message)
        self.tree.bind("<Double-1>", lambda _e: self.open_browser())
        self.empty_hint = ctk.CTkLabel(table_frame, text=self._t("empty_inbox"),
                                       text_color=COLORS["muted"], font=("Segoe UI", 13), justify="center")
        self.empty_hint.place(relx=0.5, rely=0.5, anchor="center")

        preview_top = ctk.CTkFrame(preview_frame, fg_color="transparent", height=68, corner_radius=0)
        preview_top.pack(fill="x")
        preview_top.pack_propagate(False)
        self.preview_title = ctk.CTkLabel(preview_top, text=self._t("message_preview"), text_color=COLORS["text"],
                                          font=("Segoe UI", 15, "bold"), anchor="w")
        self.preview_title.pack(side="left", fill="x", expand=True, padx=18)
        self._btn(preview_top, self._t("save_html"), self.save_html, "dark").pack(side="right", padx=(7, 10), pady=11)
        self._btn(preview_top, self._t("copy_text"), self.copy_text, "dark").pack(side="right", pady=11)
        self.attachments_button = self._btn(
            preview_top, self._t("attachments"), self.open_attachments, "dark", 150,
        )
        self.attachments_button.pack(side="right", padx=7, pady=11)
        self.attachments_button.configure(state="disabled")
        self.preview_meta = ctk.CTkLabel(preview_frame, text=self._t("choose_email"),
                                         text_color=COLORS["muted"], font=("Segoe UI", 11),
                                         anchor="w", justify="left")
        self.preview_meta.pack(fill="x", padx=18, pady=(0, 10))
        text_wrap = ctk.CTkFrame(preview_frame, fg_color=COLORS["surface"], corner_radius=10)
        text_wrap.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.preview = tk.Text(text_wrap, bg=COLORS["surface"], fg=COLORS["text_soft"], relief="flat", bd=0,
                               highlightthickness=0,
                               wrap="word", padx=18, pady=16, font=("Segoe UI", 13), state="normal",
                               insertbackground=COLORS["primary"], selectbackground=COLORS["primary_dim"])
        pscroll = ctk.CTkScrollbar(text_wrap, command=self.preview.yview, width=12,
                                   button_color=COLORS["card2"], button_hover_color=COLORS["primary"])
        self.preview.configure(yscrollcommand=pscroll.set)
        self.preview.pack(side="left", fill="both", expand=True, padx=(2, 0), pady=2)
        pscroll.pack(side="right", fill="y", padx=(0, 7), pady=9)
        self.preview.insert("1.0", self._t("select_message_here"))
        self.preview.configure(state="disabled")
        self.preview.tag_configure("bold", font=("Segoe UI", 13, "bold"))
        self.preview.tag_configure("italic", font=("Segoe UI", 13, "italic"))
        self.preview.tag_configure("code", font=("Cascadia Mono", 12), background=COLORS["card2"])
        self.preview.tag_configure("h1", font=("Segoe UI", 21, "bold"), foreground=COLORS["primary"])
        self.preview.tag_configure("h2", font=("Segoe UI", 18, "bold"), foreground=COLORS["primary"])
        self.preview.tag_configure("h3", font=("Segoe UI", 15, "bold"))
        self.preview.tag_configure("quote", lmargin1=24, lmargin2=24, foreground=COLORS["muted"])
        self.preview.tag_configure("link", foreground=COLORS["blue"], underline=True)

        status = ctk.CTkFrame(main, fg_color="transparent", height=44, corner_radius=0)
        status.grid(row=4, column=0, sticky="ew", padx=30)
        status.grid_propagate(False)
        ctk.CTkLabel(status, textvariable=self.status_var, text_color=COLORS["muted"],
                     font=("Segoe UI", 11), anchor="w").pack(side="left", fill="x", expand=True)
        self.progress = ctk.CTkProgressBar(status, mode="indeterminate", width=125, height=4,
                                           fg_color=COLORS["card"], progress_color=COLORS["primary"])
        self.progress.set(0)
        self.progress.pack(side="right", pady=18)
        self._update_metrics()

    def selected_account(self) -> Account | None:
        index = self.selected_account_index
        if index is None or not 0 <= index < len(self.accounts):
            return None
        return self.accounts[index]

    def _select_account(self, index: int) -> None:
        if not 0 <= index < len(self.accounts):
            self.selected_account_index = None
            return
        self.selected_account_index = index
        for button_index, button in enumerate(self.account_buttons):
            selected = button_index == index
            button.configure(
                fg_color=COLORS["primary_dim"] if selected else "transparent",
                hover_color=COLORS["card2"],
                text_color=COLORS["text"] if selected else COLORS["text_soft"],
                border_color=COLORS["primary"] if selected else COLORS["border"],
            )

    def _refresh_account_list(self) -> None:
        for widget in self.account_list.winfo_children():
            widget.destroy()
        self.account_buttons.clear()
        if not self.accounts:
            self.selected_account_index = None
            ctk.CTkLabel(
                self.account_list, text=self._t("no_accounts"),
                text_color=COLORS["muted"], font=("Segoe UI", 11), justify="center",
            ).grid(row=0, column=0, sticky="ew", padx=12, pady=28)
        else:
            if self.selected_account_index is None:
                self.selected_account_index = 0
            self.selected_account_index = min(self.selected_account_index, len(self.accounts) - 1)
            for index, account in enumerate(self.accounts):
                connected = bool(self.connected_account and self.connected_account.id == account.id)
                marker = "●" if connected else "○"
                # LRM keeps account names and email addresses left-to-right even
                # while the surrounding interface is Arabic.
                sync_text = f"\n    {self._t('last_sync')}: {account.last_sync}" if account.last_sync else ""
                account_text = force_ltr(f"{marker}   {account.label}{sync_text}")
                button = ctk.CTkButton(
                    self.account_list, text=account_text, anchor="w",
                    command=lambda item=index: self._select_account(item),
                    fg_color="transparent", hover_color=COLORS["card2"],
                    text_color=COLORS["text_soft"], border_width=1,
                    border_color=COLORS["border"], corner_radius=10,
                    height=66 if account.last_sync else 52,
                    font=("Segoe UI", 11, "bold"),
                )
                button.grid(row=index, column=0, sticky="ew", padx=3, pady=(3, 4))
                button.bind("<Double-Button-1>", lambda _event: self.connect_selected())
                self.account_buttons.append(button)
            self._select_account(self.selected_account_index)
        if hasattr(self.account_list, "_scrollbar"):
            if len(self.accounts) > 8:
                self.account_list._scrollbar.grid()
            else:
                self.account_list._scrollbar.grid_remove()
        self.account_count_label.configure(text=str(len(self.accounts)))
        self._update_metrics()

    def add_account(self) -> None:
        dialog = AccountDialog(self, translator=self._t, language=self.language)
        self.wait_window(dialog)
        if dialog.result:
            self.accounts.append(dialog.result)
            self.selected_account_index = len(self.accounts) - 1
            self._save_accounts()
            self._refresh_account_list()
            self.status_var.set(self._t("account_added"))

    def edit_account(self) -> None:
        account = self.selected_account()
        if not account:
            messagebox.showinfo("Zmail", self._t("select_account"))
            return
        index = self.accounts.index(account)
        dialog = AccountDialog(self, account, self._t, self.language)
        self.wait_window(dialog)
        if dialog.result:
            dialog.result.folder = account.folder
            dialog.result.last_sync = account.last_sync
            self.accounts[index] = dialog.result
            self._save_accounts()
            self._refresh_account_list()

    def delete_account(self) -> None:
        account = self.selected_account()
        if not account:
            messagebox.showinfo("Zmail", self._t("select_account"))
            return
        if not messagebox.askyesno("Zmail", self._t("delete_confirm", email=account.email)):
            return
        if self.connected_account and self.connected_account.id == account.id:
            self.client.disconnect()
            self.connected_account = None
            self.connection_state = "offline"
            self.connection_var.set(self._t("offline"))
            self.connection_label.configure(text_color=COLORS["muted"])
        removed_index = self.accounts.index(account)
        self.accounts.remove(account)
        if self.accounts:
            self.selected_account_index = min(removed_index, len(self.accounts) - 1)
        else:
            self.selected_account_index = None
        self._save_accounts()
        self._refresh_account_list()

    def bulk_add(self) -> None:
        dialog = BulkDialog(self, self._t)
        self.wait_window(dialog)
        if not dialog.result:
            return
        added, errors = [], []
        existing = {a.email.casefold() for a in self.accounts}
        for number, line in enumerate(dialog.result.splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            try:
                if "," in line:
                    name, email, password = [x.strip() for x in line.split(",", 2)]
                else:
                    email, password = line.split(":", 1)
                    name = ""
                email = email.strip()
                if "@" not in email or not password or email.casefold() in existing:
                    raise ValueError
                added.append(Account(name=name, email=email, password=password))
                existing.add(email.casefold())
            except Exception:
                errors.append(str(number))
        self.accounts.extend(added)
        self._save_accounts()
        self._refresh_account_list()
        messagebox.showinfo(f"Zmail · {self._t('bulk_import')}",
                            self._t("import_result", count=len(added), errors=', '.join(errors) or '0'))

    def open_help(self) -> None:
        account = self.selected_account()
        dialog = HelpDialog(self, self.language, self._t, account.email if account else "")
        self.wait_window(dialog)

    def _save_accounts(self) -> None:
        try:
            self.account_store.save(self.accounts)
        except Exception as exc:
            messagebox.showerror("Zmail · Storage", str(exc))

    def _invalidate(self, *channels: str) -> None:
        for channel in channels:
            self.tokens[channel] = self.tokens.get(channel, 0) + 1
            future = self.futures.get(channel)
            if future:
                future.cancel()

    def _submit(self, channel: str, task: Callable[[], Any], handler: Callable[[Any], None]) -> None:
        self._invalidate(channel)
        token = self.tokens[channel]
        self.active_jobs += 1
        if self.active_jobs == 1:
            self.progress.start()
        future = self.executor.submit(task)
        self.futures[channel] = future

        def finished(done: Future[Any]) -> None:
            try:
                value = done.result()
                self.results.put((channel, token, handler, True, value))
            except CancelledError:
                self.results.put((channel, token, handler, None, None))
            except Exception as exc:
                self.results.put((channel, token, handler, False, exc))
        future.add_done_callback(finished)

    def _poll_results(self) -> None:
        while True:
            try:
                channel, token, handler, ok, value = self.results.get_nowait()
            except queue.Empty:
                break
            self.active_jobs = max(0, self.active_jobs - 1)
            if token != self.tokens.get(channel):
                continue
            if ok is True:
                handler(value)
            elif ok is False:
                self.status_var.set(self._t("request_failed"))
                messagebox.showerror(self._t("mail_error"), str(value))
        if self.active_jobs == 0:
            self.progress.stop()
        self.after(40 if self.active_jobs else 180, self._poll_results)

    def connect_selected(self) -> None:
        account = self.selected_account()
        if not account:
            messagebox.showinfo("Zmail", self._t("select_account"))
            return
        self._invalidate("headers", "message")
        self.server_search = None
        self.search_var.set("")
        self.status_var.set(self._t("connecting", email=account.email))
        self.connection_state = "connecting_state"
        self.connection_var.set(self._t("connecting_state"))
        page_size = max(self.PAGE_SIZE_MIN, int(self.settings.get("page_size", 50)))

        def task() -> tuple[Any, ...]:
            server = self.client.connect(account)
            folders = self.client.folders()
            headers, total, more = self.client.fetch_headers_page(account.folder, 0, page_size)
            return account, server, folders, headers, total, more

        def done(result: tuple[Any, ...]) -> None:
            acc, server, folders, headers, total, more = result
            self.connected_account = acc
            acc.last_sync = datetime.now().strftime("%Y-%m-%d %H:%M")
            self._save_accounts()
            self.folder_var.set(acc.folder)
            self.folder_combo.configure(values=folders or ["INBOX"])
            self.headers = list(headers)
            self.total_messages, self.has_more = total, more
            self.connection_state = "online"
            self.connection_var.set(self._t("online"))
            self.connection_label.configure(text_color=COLORS["green"])
            self.status_var.set(self._t("connected", server=server, loaded=len(headers), total=total))
            self._refresh_account_list()
            self._render_headers()
        self._submit("session", task, done)

    def refresh(self) -> None:
        if not self.connected_account:
            messagebox.showinfo("Zmail", self._t("connect_first"))
            return
        folder = self.folder_var.get() or "INBOX"
        page_size = max(self.PAGE_SIZE_MIN, int(self.settings.get("page_size", 50)))
        self.status_var.set(self._t("refreshing", folder=folder))
        self._invalidate("message")

        def task() -> tuple[Any, ...]:
            return self._fetch_headers(folder, 0, page_size)

        def done(result: tuple[Any, ...]) -> None:
            headers, total, more = result
            self.headers = list(headers)
            self.total_messages, self.has_more = total, more
            self.connected_account.folder = folder
            self.connected_account.last_sync = datetime.now().strftime("%Y-%m-%d %H:%M")
            self._save_accounts()
            self._refresh_account_list()
            self._render_headers()
            if self.server_search:
                self.status_var.set(self._t("search_results", count=total))
            else:
                self.status_var.set(self._t("updated", loaded=len(headers), total=total))
        self._submit("headers", task, done)

    def load_more(self) -> None:
        if not self.connected_account:
            messagebox.showinfo("Zmail", self._t("connect_first"))
            return
        if not self.has_more:
            self.status_var.set(self._t("all_loaded"))
            return
        folder = self.folder_var.get() or "INBOX"
        offset = len(self.headers)
        page_size = max(self.PAGE_SIZE_MIN, int(self.settings.get("page_size", 50)))
        self.status_var.set(self._t("loading_page", start=offset + 1, end=offset + page_size))

        def task() -> tuple[Any, ...]:
            return self._fetch_headers(folder, offset, page_size)

        def done(result: tuple[Any, ...]) -> None:
            headers, total, more = result
            self.headers.extend(headers)
            self.total_messages, self.has_more = total, more
            self._render_headers()
            self.status_var.set(self._t("page_loaded", loaded=len(self.headers), total=total))
        self._submit("headers", task, done)

    def _fetch_headers(self, folder: str, offset: int, page_size: int) -> tuple[list[MessageHeader], int, bool]:
        if self.server_search and self.server_search.active:
            return self.client.search_headers(folder, self.server_search, offset, page_size)
        return self.client.fetch_headers_page(folder, offset, page_size)

    def open_advanced_search(self) -> None:
        if not self.connected_account:
            messagebox.showinfo("Zmail", self._t("connect_first"))
            return
        dialog = SearchDialog(self, self._t, self.server_search)
        self.wait_window(dialog)
        if dialog.result is None:
            return
        self.server_search = dialog.result if dialog.result.active else None
        self.search_var.set("")
        self.refresh()

    def _schedule_filter(self, _event: tk.Event[Any] | None = None) -> None:
        if self.search_after:
            self.after_cancel(self.search_after)
        self.search_after = self.after(160, self._render_headers)

    def _render_headers(self) -> None:
        needle = self.search_var.get().strip().casefold()
        rows = [row for row in self.headers if not needle or needle in row.search_blob]
        self.tree.delete(*self.tree.get_children())
        self.header_by_uid = {row.uid: row for row in rows}
        for index, row in enumerate(rows):
            tags = []
            if index % 2:
                tags.append("alt")
            if not row.seen:
                tags.append("unread")
            sender_ltr = force_ltr(row.sender)
            self.tree.insert("", "end", iid=row.uid,
                             values=(self._t("read") if row.seen else self._t("new"), sender_ltr, row.subject,
                                     row.date, format_bytes(row.size)), tags=tuple(tags))
        if rows:
            self.empty_hint.place_forget()
        else:
            hint = self._t("no_match") if needle or self.server_search else self._t("empty_inbox")
            self.empty_hint.configure(text=hint)
            self.empty_hint.place(relx=0.5, rely=0.5, anchor="center")
        self._update_metrics()

    def _schedule_message(self, _event: tk.Event[Any] | None = None) -> None:
        if self.message_after:
            self.after_cancel(self.message_after)
        self.message_after = self.after(140, self._load_selected_message)

    def _load_selected_message(self) -> None:
        selected = self.tree.selection()
        if not selected or not self.connected_account:
            return
        uid = selected[0]
        folder = self.folder_var.get() or "INBOX"
        key = (self.connected_account.id, folder, uid)
        if key in self.cache:
            detail = self.cache.pop(key)
            self.cache[key] = detail
            self._render_message(detail)
            self.status_var.set(self._t("message_cache"))
            return
        self.status_var.set(self._t("loading_message", uid=uid))

        def task() -> MessageDetail:
            return self.client.fetch_message(folder, uid, bool(self.settings.get("mark_seen", False)))

        def done(detail: MessageDetail) -> None:
            if not self.tree.selection() or self.tree.selection()[0] != detail.uid:
                return
            self.cache[key] = detail
            while len(self.cache) > self.CACHE_SIZE or sum(item.raw_size for item in self.cache.values()) > self.CACHE_BYTES_MAX:
                self.cache.popitem(last=False)
            self._render_message(detail)
            self.status_var.set(self._t("message_ready", size=format_bytes(detail.raw_size)))
            self._update_metrics()
        self._submit("message", task, done)

    def _render_message(self, detail: MessageDetail) -> None:
        self.selected_detail = detail
        downloadable = sum(not item.inline for item in detail.attachments)
        self.attachments_button.configure(
            text=f"{self._t('attachments')} ({downloadable})",
            state="normal" if downloadable else "disabled",
        )
        self.preview_title.configure(text=detail.subject[:110])
        sender_ltr = force_ltr(detail.sender)
        recipients_ltr = force_ltr(detail.recipients)
        self.preview_meta.configure(
            text=f"{self._t('from')}  {sender_ltr}\n{self._t('to')}    {recipients_ltr}     ·     "
                 f"{detail.date}     ·     {format_bytes(detail.raw_size)}")
        self.preview.configure(state="normal")
        self.preview.delete("1.0", "end")
        if detail.html:
            parser = RichTextParser()
            try:
                parser.feed(detail.html)
                parser.close()
                wrote_content = False
                for text, tags in parser.segments:
                    self.preview.insert("end", text, tags)
                    wrote_content = wrote_content or bool(text.strip())
                if not wrote_content:
                    self.preview.insert("end", compact_plain_text(detail.text) or self._t("html_fallback"))
            except Exception:
                self.preview.insert("end", compact_plain_text(detail.text) or self._t("html_fallback"))
        else:
            self.preview.insert("end", compact_plain_text(detail.text) or self._t("empty_message"))
        self.preview.configure(state="disabled")
        self.preview.yview_moveto(0)

    def _update_metrics(self) -> None:
        if not hasattr(self, "metric_values"):
            return
        unread = sum(not row.seen for row in self.headers)
        values = {"accounts": len(self.accounts), "loaded": len(self.headers), "unread": unread, "cache": len(self.cache)}
        for key, value in values.items():
            self.metric_values[key].configure(text=str(value))

    @staticmethod
    def _inline_images(detail: MessageDetail) -> dict[str, tuple[str, bytes]]:
        return {
            item.content_id: (item.content_type, item.data)
            for item in detail.attachments
            if item.inline and item.content_id and item.content_type.startswith("image/")
        }

    def _email_document_for_selected(self) -> str | None:
        if not self.selected_detail:
            messagebox.showinfo("Zmail", self._t("select_message_wait"))
            return None
        return safe_email_document(
            self.selected_detail.html,
            self.selected_detail.text,
            self._inline_images(self.selected_detail),
        )

    def _html_for_selected(self) -> str | None:
        if not self.selected_detail:
            messagebox.showinfo("Zmail", self._t("select_message_wait"))
            return None
        return safe_html_document(
            self.selected_detail.html, self.selected_detail.text,
            self.selected_detail.subject, self.language,
            self._inline_images(self.selected_detail),
        )

    def open_browser(self) -> None:
        document = self._email_document_for_selected()
        if document is None:
            return
        assert self.selected_detail
        HtmlViewerDialog(self, document, self.selected_detail.subject, self._t)

    def open_attachments(self) -> None:
        if not self.selected_detail:
            messagebox.showinfo("Zmail", self._t("select_message"))
            return
        downloadable = tuple(item for item in self.selected_detail.attachments if not item.inline)
        if not downloadable:
            messagebox.showinfo("Zmail", self._t("no_attachments"))
            return
        AttachmentDialog(self, downloadable, self._t)

    def save_html(self) -> None:
        document = self._email_document_for_selected()
        if document is None:
            return
        path = filedialog.asksaveasfilename(title=self._t("save_html_title"), defaultextension=".html",
                                            filetypes=[("HTML", "*.html")])
        if path:
            Path(path).write_text(document, encoding="utf-8")
            self.status_var.set(self._t("html_saved"))

    def copy_text(self) -> None:
        if not self.selected_detail:
            messagebox.showinfo("Zmail", self._t("select_message"))
            return
        self.clipboard_clear()
        self.clipboard_append(self.selected_detail.text or self._t("no_plain_text"))
        self.status_var.set(self._t("text_copied"))

    def _close(self) -> None:
        self.settings["window_geometry"] = self.geometry()
        self.settings["language"] = self.language
        try:
            self.settings_store.save(self.settings)
        except Exception:
            pass
        self._invalidate("session", "headers", "message")
        self.executor.shutdown(wait=False, cancel_futures=True)
        self.client.disconnect()
        self.destroy()


def run() -> None:
    app = ZmailApp()
    app.mainloop()
