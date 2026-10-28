# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Constrained email verification for an approved ATS signup."""
from __future__ import annotations

import email
import imaplib
import re
from datetime import datetime, timezone
from email.message import Message
from email.utils import parsedate_to_datetime, parseaddr
from html import unescape
from urllib.parse import urlsplit

import keyring

IMAP_SERVICE = "applypilot-imap"
_URL = re.compile(r"https://[^\s<>\"']+", re.I)


def save_imap_settings(host: str, user: str, app_password: str) -> None:
    if not host.strip() or not user.strip() or not app_password:
        raise ValueError("IMAP host, user and app password are required")
    keyring.set_password(IMAP_SERVICE, "host", host.strip())
    keyring.set_password(IMAP_SERVICE, "user", user.strip())
    keyring.set_password(IMAP_SERVICE, "app-password", app_password)


def _message_text(message: Message) -> str:
    parts = message.walk() if message.is_multipart() else (message,)
    output = []
    for part in parts:
        if part.get_content_type() not in {"text/plain", "text/html"}:
            continue
        payload = part.get_payload(decode=True)
        if payload:
            output.append(payload.decode(part.get_content_charset() or "utf-8", errors="replace"))
    return unescape("\n".join(output))


def _allowed(link_host: str, tenant_host: str, known_verification_hosts: tuple[str, ...]) -> bool:
    link_host, tenant_host = link_host.casefold().rstrip("."), tenant_host.casefold().rstrip(".")
    return link_host == tenant_host or link_host.endswith("." + tenant_host) or link_host in {
        item.casefold().rstrip(".") for item in known_verification_hosts
    }


def find_verification_link(
    tenant_host: str, sender_domain: str, after: datetime, *,
    known_verification_hosts: tuple[str, ...] = (), mailbox_factory=None,
) -> str:
    host = keyring.get_password(IMAP_SERVICE, "host")
    user = keyring.get_password(IMAP_SERVICE, "user")
    password = keyring.get_password(IMAP_SERVICE, "app-password")
    if not all((host, user, password)):
        raise RuntimeError("IMAP settings are not configured")
    after = after if after.tzinfo else after.replace(tzinfo=timezone.utc)
    factory = mailbox_factory or imaplib.IMAP4_SSL
    with factory(host) as mailbox:
        mailbox.login(user, password)
        mailbox.select("INBOX", readonly=True)
        status, rows = mailbox.search(None, "SINCE", after.strftime("%d-%b-%Y"))
        if status != "OK":
            raise RuntimeError("verification mailbox search failed")
        candidates: list[tuple[datetime, str]] = []
        for message_id in reversed(rows[0].split()):
            status, fetched = mailbox.fetch(message_id, "(RFC822)")
            if status != "OK":
                continue
            raw = next((item[1] for item in fetched if isinstance(item, tuple)), None)
            if not raw:
                continue
            message = email.message_from_bytes(raw)
            from_domain = parseaddr(message.get("From", ""))[1].rpartition("@")[2].casefold()
            if from_domain != sender_domain.casefold() and not from_domain.endswith("." + sender_domain.casefold()):
                continue
            try:
                received = parsedate_to_datetime(message.get("Date", "")).astimezone(timezone.utc)
            except (TypeError, ValueError):
                continue
            if received < after.astimezone(timezone.utc):
                continue
            links = {link.rstrip(".,);]") for link in _URL.findall(_message_text(message))
                     if _allowed(urlsplit(link.rstrip(".,);]")).hostname or "", tenant_host, known_verification_hosts)}
            if len(links) == 1:
                candidates.append((received, links.pop()))
        if not candidates:
            raise RuntimeError("no matching verification message with exactly one allowed link")
        return max(candidates, key=lambda item: item[0])[1]


def verify_email(page, tenant_host: str, sender_domain: str, after: datetime, *, known_verification_hosts: tuple[str, ...] = ()) -> str:
    link = find_verification_link(tenant_host, sender_domain, after, known_verification_hosts=known_verification_hosts)
    page.goto(link)
    return "verified"
