# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Bounded read-only verification mail, independent of app connectors and Keychain."""
from __future__ import annotations

import email
import imaplib
import os
import re
import ssl
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from email.header import decode_header, make_header
from email.message import Message
from email.utils import getaddresses, parsedate_to_datetime
from html import unescape
from pathlib import Path
from typing import Callable, Mapping, Protocol
from urllib.parse import urlsplit

from .credentials import FileCredentialStore, SecretPassword

_URL = re.compile(r"https://[^\s<>\"']+", re.I)
_SUBJECT = r"(?i)\b(?:verify|verification|confirm|activate|activation|one[- ]time|security code)\b"


@dataclass(frozen=True)
class VerificationLinkRule:
    host: str
    path_pattern: str

    def allows(self, link: str) -> bool:
        try:
            parsed = urlsplit(link)
            return bool(parsed.scheme == "https" and not parsed.username and not parsed.password
                        and parsed.port in {None, 443}
                        and (parsed.hostname or "").casefold().rstrip(".") == self.host.casefold().rstrip(".")
                        and re.fullmatch(self.path_pattern, parsed.path))
        except (ValueError, re.error):
            return False


@dataclass(frozen=True, repr=False)
class ImapSettings:
    host: str
    user: str
    password: SecretPassword
    port: int = 993

    def __post_init__(self) -> None:
        if (self.port != 993 or not re.fullmatch(r"[A-Za-z0-9.-]+", self.host)
                or not self.user or any(c in self.user for c in "\r\n") or not self.password.reveal()):
            raise ValueError("mailbox_configuration_invalid")

    def __repr__(self) -> str:
        return "ImapSettings(<private>)"

    @classmethod
    def from_environment(cls, app_dir: Path | None = None, *, environ: Mapping[str, str] | None = None):
        """Only the explicit environment and app's private .env; never CWD/Keychain."""
        if app_dir is None:
            from applypilot import config
            app_dir = config.APP_DIR
        values: dict[str, str] = {}
        path = Path(app_dir) / ".env"
        if path.is_file():
            from dotenv import dotenv_values
            values.update({key: value for key, value in dotenv_values(path).items() if value is not None})
        values.update(os.environ if environ is None else environ)
        host = values.get("APPLYPILOT_IMAP_HOST", "").strip()
        user = values.get("APPLYPILOT_IMAP_USER", "").strip()
        password = values.get("APPLYPILOT_IMAP_PASSWORD", "")
        if not all((host, user, password)):
            return None
        try:
            port = int(values.get("APPLYPILOT_IMAP_PORT", "993"))
            if port != 993 or not re.fullmatch(r"[A-Za-z0-9.-]+", host) or any(c in user for c in "\r\n"):
                raise ValueError
        except ValueError:
            raise ValueError("mailbox_configuration_invalid") from None
        return cls(host, user, SecretPassword(password), port)


@dataclass(frozen=True, repr=False)
class VerificationRequest:
    recipient: str
    tenant_host: str
    after: datetime
    sender_domains: tuple[str, ...]
    link_rules: tuple[VerificationLinkRule, ...] = ()
    otp_pattern: str | None = None
    subject_pattern: str = _SUBJECT
    deadline: float | None = None

    def __post_init__(self) -> None:
        if not re.fullmatch(r"[^\s@<>\"\\()]+@[^\s@<>\"\\()]+", self.recipient) or not self.tenant_host:
            raise ValueError("verification_request_invalid")
        if not self.sender_domains or (not self.link_rules and not self.otp_pattern):
            raise ValueError("verification_policy_unconfigured")
        if self.after.tzinfo is None:
            raise ValueError("verification_request_time_must_be_aware")
        for pattern in (self.subject_pattern, self.otp_pattern):
            if pattern:
                re.compile(pattern)


@dataclass(frozen=True, repr=False)
class VerificationMessage:
    uid: str
    received: datetime
    link: str | None = field(default=None, repr=False)
    code: SecretPassword | None = field(default=None, repr=False)

    def __repr__(self) -> str:
        return "VerificationMessage(<private>)"


class MailboxClient(Protocol):
    @property
    def configured(self) -> bool: ...
    def wait_for_verification(self, request: VerificationRequest) -> VerificationMessage: ...


def _message_text(message: Message) -> str:
    parts = message.walk() if message.is_multipart() else (message,)
    output = []
    for part in parts:
        if part.get_content_type() not in {"text/plain", "text/html"} or part.get_content_disposition() == "attachment":
            continue
        payload = part.get_payload(decode=True)
        if payload:
            try:
                output.append(payload.decode(part.get_content_charset() or "utf-8", errors="replace"))
            except LookupError:
                output.append(payload.decode("utf-8", errors="replace"))
    return unescape("\n".join(output))


def _received(message: Message, metadata: bytes = b"") -> datetime | None:
    internal = re.search(rb'INTERNALDATE "([^\"]+)"', metadata)
    try:
        value = (datetime.strptime(internal[1].decode("ascii"), "%d-%b-%Y %H:%M:%S %z") if internal
                 else parsedate_to_datetime(message.get("Date", "")))
        return value.astimezone(timezone.utc) if value.tzinfo else None
    except (ValueError, TypeError, UnicodeError):
        return None


def _matches_headers(message: Message, request: VerificationRequest, metadata: bytes = b"") -> bool:
    senders = getaddresses(message.get_all("From", []))
    if len(senders) != 1:
        return False
    sender = senders[0][1].rpartition("@")[2].casefold().rstrip(".")
    if not any(sender == domain.casefold().rstrip(".") for domain in request.sender_domains):
        return False
    recipients = getaddresses([*message.get_all("To", []), *message.get_all("Delivered-To", []),
                               *message.get_all("X-Original-To", [])])
    if request.recipient.casefold() not in {address.casefold() for _, address in recipients}:
        return False
    received = _received(message, metadata)
    if received is None or received < request.after.astimezone(timezone.utc):
        return False
    try:
        subject = str(make_header(decode_header(message.get("Subject", ""))))
    except (LookupError, UnicodeError):
        return False
    if not re.search(request.subject_pattern, subject):
        return False
    auth = " ".join(message.get_all("Authentication-Results", []))
    return not bool(re.search(r"\b(?:dmarc|dkim)\s*=\s*(?:fail|permerror)", auth, re.I))


def parse_verification_message(raw: bytes, request: VerificationRequest, *, uid: str = "",
                               metadata: bytes = b"") -> VerificationMessage | None:
    if len(raw) > 1_048_576:
        return None
    message = email.message_from_bytes(raw)
    if not _matches_headers(message, request, metadata):
        return None
    text = _message_text(message)
    links = {link.rstrip(".,);]") for link in _URL.findall(text)
             if any(rule.allows(link.rstrip(".,);]")) for rule in request.link_rules)}
    codes = set()
    if request.otp_pattern:
        for match in re.finditer(request.otp_pattern, text):
            code = match.group(1) if match.lastindex else match.group(0)
            if re.fullmatch(r"[A-Za-z0-9-]{4,16}", code):
                codes.add(code)
    if len(links) > 1 or len(codes) > 1 or (not links and not codes):
        return None
    return VerificationMessage(uid, _received(message, metadata), next(iter(links), None),
                               SecretPassword(next(iter(codes))) if codes else None)


class ImapMailbox:
    def __init__(self, settings: ImapSettings | None = None, *, app_dir: Path | None = None,
                 mailbox_factory=None, clock: Callable[[], float] = time.monotonic,
                 sleep: Callable[[float], None] = time.sleep, max_wait_seconds: float = 120) -> None:
        self.settings = settings or ImapSettings.from_environment(app_dir)
        if self.settings is None:
            stored = FileCredentialStore(app_dir).load_settings("imap")
            if stored:
                self.settings = ImapSettings(stored["host"], stored["user"], SecretPassword(stored["password"]))
        self.factory = mailbox_factory or imaplib.IMAP4_SSL
        self.clock, self.sleep = clock, sleep
        self.max_wait_seconds = min(120.0, max(0.0, max_wait_seconds))

    @property
    def configured(self) -> bool:
        return self.settings is not None

    def verify_connection(self) -> None:
        """Open the inbox read-only without reading any messages."""
        settings = self.settings
        if settings is None:
            raise RuntimeError("mailbox_unconfigured")
        try:
            with self.factory(settings.host, settings.port, ssl_context=ssl.create_default_context(),
                              timeout=10.0) as mailbox:
                if mailbox.login(settings.user, settings.password.reveal())[0] != "OK":
                    raise imaplib.IMAP4.error()
                if mailbox.select("INBOX", readonly=True)[0] != "OK":
                    raise imaplib.IMAP4.error()
        except (OSError, imaplib.IMAP4.error):
            raise RuntimeError("mailbox_connection_failed") from None

    def wait_for_verification(self, request: VerificationRequest) -> VerificationMessage:
        if self.settings is None:
            raise RuntimeError("mailbox_unconfigured")
        end = min(self.clock() + self.max_wait_seconds,
                  request.deadline if request.deadline is not None else float("inf"))
        while self.clock() < end:
            try:
                found = self._poll(request, end)
                if found is not None:
                    return found
            except (OSError, imaplib.IMAP4.error):
                pass
            remaining = end - self.clock()
            if remaining > 0:
                self.sleep(min(3.0, remaining))
        raise RuntimeError("verification_email_timeout")

    def _poll(self, request: VerificationRequest, end: float) -> VerificationMessage | None:
        settings = self.settings

        def call(mailbox, method, *args, **kwargs):
            remaining = end - self.clock()
            if remaining <= 0:
                raise RuntimeError("verification_email_timeout")
            # Reset the transport deadline before every read, rather than letting
            # twenty sequential fetches each renew a ten-second socket timeout.
            socket = getattr(mailbox, "sock", None)
            if socket is not None:
                socket.settimeout(min(10.0, remaining))
            return getattr(mailbox, method)(*args, **kwargs)

        with self.factory(settings.host, settings.port, ssl_context=ssl.create_default_context(),
                          timeout=max(0.1, min(10.0, end - self.clock()))) as mailbox:
            call(mailbox, "login", settings.user, settings.password.reveal())
            if call(mailbox, "select", "INBOX", readonly=True)[0] != "OK":
                raise imaplib.IMAP4.error("mailbox_readonly_select_failed")
            since = (request.after - timedelta(days=1)).strftime("%d-%b-%Y")
            status, rows = call(mailbox, "uid", "search", None, "SINCE", since,
                                "TO", '"' + request.recipient + '"')
            if status != "OK":
                raise imaplib.IMAP4.error("verification_search_failed")
            found = []
            for uid in reversed((rows[0] or b"").split()[-20:]):
                if self.clock() >= end:
                    break
                status, parts = call(mailbox, "uid", "fetch", uid, "(UID INTERNALDATE RFC822.SIZE BODY.PEEK[HEADER.FIELDS "
                                     "(FROM TO DELIVERED-TO X-ORIGINAL-TO DATE SUBJECT AUTHENTICATION-RESULTS)])")
                row = next((part for part in parts if isinstance(part, tuple)), None) if status == "OK" else None
                if row is None or not _matches_headers(email.message_from_bytes(row[1]), request, row[0]):
                    continue
                size = re.search(rb"RFC822.SIZE (\d+)", row[0])
                if size and int(size[1]) > 1_048_576:
                    continue
                status, parts = call(mailbox, "uid", "fetch", uid, "(UID INTERNALDATE BODY.PEEK[])")
                row = next((part for part in parts if isinstance(part, tuple)), None) if status == "OK" else None
                if row is not None:
                    parsed = parse_verification_message(row[1], request, uid=uid.decode("ascii"), metadata=row[0])
                    if parsed:
                        found.append(parsed)
            return max(found, key=lambda item: item.received) if found else None


def save_imap_settings(host: str, user: str, app_password: str, *, app_dir: Path | None = None) -> None:
    if not re.fullmatch(r"[A-Za-z0-9.-]+", host) or not user.strip() or not app_password or any(c in user for c in "\r\n"):
        raise ValueError("mailbox_configuration_invalid")
    FileCredentialStore(app_dir).save_settings("imap", {"host": host, "user": user.strip(), "password": app_password})


def find_verification_link(tenant_host: str, sender_domain: str, after: datetime, *,
                           known_verification_hosts: tuple[str, ...] = (), mailbox_factory=None,
                           recipient: str = "", app_dir: Path | None = None,
                           link_rules: tuple[VerificationLinkRule, ...] = (), deadline: float | None = None) -> str:
    if known_verification_hosts and not link_rules:
        raise ValueError("verification_policy_unconfigured")
    mailbox = ImapMailbox(app_dir=app_dir, mailbox_factory=mailbox_factory)
    if not mailbox.configured:
        raise RuntimeError("mailbox_unconfigured")
    request = VerificationRequest(recipient or mailbox.settings.user, tenant_host, after, (sender_domain,),
                                  link_rules, deadline=deadline)
    message = mailbox.wait_for_verification(request)
    if message.link is None:
        raise RuntimeError("verification_link_missing")
    return message.link


def verify_email(page, tenant_host: str, sender_domain: str, after: datetime, **kwargs) -> str:
    """Compatibility helper; route through the guarded account controller."""
    from .signup import visit_verification_link
    link_rules = kwargs.get("link_rules", ())
    link = find_verification_link(tenant_host, sender_domain, after, **kwargs)
    visit_verification_link(page, link, link_rules=link_rules, application_hosts=(tenant_host,),
                            auth_hosts=(tenant_host,), deadline=kwargs.get("deadline"))
    from .sessions import SessionStore
    if not SessionStore.is_signed_in(page):
        raise RuntimeError("email_verification_unconfirmed")
    return "verified"
