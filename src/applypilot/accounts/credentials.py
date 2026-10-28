# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Generate ATS credentials and keep their values out of diagnostics."""
from __future__ import annotations

import secrets
import string
from dataclasses import dataclass
from typing import Mapping

import keyring

SERVICE = "applypilot"
_DEFAULT_SYMBOLS = "!@#$%^&*_-+="


class SecretPassword:
    """A deliberately non-printing password value.

    Browser code must explicitly call :meth:`reveal`; normal formatting,
    reprs, exceptions and serializers see only the redaction marker.
    """

    __slots__ = ("__value",)

    def __init__(self, value: str) -> None:
        self.__value = value

    def reveal(self) -> str:
        return self.__value

    def __repr__(self) -> str:
        return "SecretPassword(<redacted>)"

    def __str__(self) -> str:
        return "<redacted>"


@dataclass(frozen=True)
class PasswordPolicy:
    length: int = 20
    uppercase: bool = True
    lowercase: bool = True
    digits: bool = True
    symbols: bool = True
    allowed_symbols: str = _DEFAULT_SYMBOLS


def _policy(value: PasswordPolicy | Mapping[str, object] | None) -> PasswordPolicy:
    if value is None or isinstance(value, PasswordPolicy):
        result = value or PasswordPolicy()
    else:
        aliases = {"min_length": "length", "require_upper": "uppercase", "require_lower": "lowercase",
                   "require_digit": "digits", "require_symbol": "symbols", "symbols_allowed": "allowed_symbols"}
        data = {aliases.get(k, k): v for k, v in value.items()}
        result = PasswordPolicy(**data)  # type: ignore[arg-type]
    if result.length < 1:
        raise ValueError("password policy length must be positive")
    if result.symbols and not result.allowed_symbols:
        raise ValueError("password policy requires at least one allowed symbol")
    return result


def generate_password(policy: PasswordPolicy | Mapping[str, object] | None = None) -> SecretPassword:
    rules = _policy(policy)
    groups = []
    if rules.uppercase:
        groups.append(string.ascii_uppercase)
    if rules.lowercase:
        groups.append(string.ascii_lowercase)
    if rules.digits:
        groups.append(string.digits)
    if rules.symbols:
        groups.append(rules.allowed_symbols)
    if not groups:
        raise ValueError("password policy must enable a character class")
    chars = [secrets.choice(group) for group in groups]
    alphabet = "".join(groups)
    chars.extend(secrets.choice(alphabet) for _ in range(max(20, rules.length) - len(chars)))
    secrets.SystemRandom().shuffle(chars)
    return SecretPassword("".join(chars))


def username(tenant_host: str, email: str) -> str:
    return f"{tenant_host.casefold().strip()}|{email.strip().casefold()}"


def save_password(tenant_host: str, email: str, password: SecretPassword) -> None:
    keyring.set_password(SERVICE, username(tenant_host, email), password.reveal())


def load_password(tenant_host: str, email: str) -> SecretPassword | None:
    value = keyring.get_password(SERVICE, username(tenant_host, email))
    return SecretPassword(value) if value is not None else None


def get_or_create_password(tenant_host: str, email: str, policy: PasswordPolicy | Mapping[str, object] | None = None) -> SecretPassword:
    existing = load_password(tenant_host, email)
    if existing is not None:
        return existing
    password = generate_password(policy)
    save_password(tenant_host, email, password)
    return password


def forget_password(tenant_host: str, email: str) -> None:
    try:
        keyring.delete_password(SERVICE, username(tenant_host, email))
    except keyring.errors.PasswordDeleteError:
        pass
