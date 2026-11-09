# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Generate ATS credentials and keep their values out of diagnostics."""
from __future__ import annotations

import fcntl
import json
import os
import secrets
import stat
import string
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, Mapping, Protocol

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


def username(tenant_host: str, email: str, *, namespace: str = "") -> str:
    if namespace:
        return json.dumps([namespace, tenant_host.casefold().strip(), email.strip().casefold()], separators=(",", ":"))
    return f"{tenant_host.casefold().strip()}|{email.strip().casefold()}"


@dataclass(repr=False)
class CredentialRecord:
    password: SecretPassword
    state: str = "pending"
    signup_submitted: bool = False
    signup_attempts: int = 0
    requested_at: str = ""
    job_url: str = ""

    def __repr__(self) -> str:
        return f"CredentialRecord(state={self.state!r}, password=<redacted>)"


class CredentialStore(Protocol):
    def load(self, tenant_host: str, email: str, *, namespace: str = "") -> CredentialRecord | None: ...
    def save(self, tenant_host: str, email: str, record: CredentialRecord, *, namespace: str = "") -> None: ...
    def forget(self, tenant_host: str, email: str, *, namespace: str = "") -> None: ...


def _private_file(path: Path) -> None:
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o600:
        raise ValueError("account_secret_file_permissions_invalid")


class FileCredentialStore:
    """Encrypted, owner-only local vault; never accesses an OS credential manager.

    The file key is intentionally local for unattended operation. Its permissions
    protect the same-user boundary; encryption does not protect a compromised user.
    Missing/corrupt existing keys are errors, never reasons to replace credentials.
    """

    def __init__(self, app_dir: Path | None = None) -> None:
        if app_dir is None:
            from applypilot import config
            app_dir = config.APP_DIR
        self.directory = Path(app_dir) / "accounts"
        self.path = self.directory / "credentials.enc"
        self.key_path = self.directory / "secrets.key"

    @contextmanager
    def _locked(self, *, write: bool = False) -> Iterator[None]:
        if not self.directory.exists() and not write:
            yield
            return
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        info = self.directory.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid():
            raise ValueError("account_vault_directory_invalid")
        os.chmod(self.directory, 0o700)
        descriptor = os.open(self.directory / "vault.lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
        try:
            _private_file(self.directory / "vault.lock")
            fcntl.flock(descriptor, fcntl.LOCK_EX)
            yield
        finally:
            fcntl.flock(descriptor, fcntl.LOCK_UN)
            os.close(descriptor)

    def _cipher(self, *, create: bool = False):
        from cryptography.fernet import Fernet
        if not self.key_path.exists():
            if self.path.exists() or not create:
                raise ValueError("account_vault_key_missing")
            descriptor = os.open(self.key_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
            with os.fdopen(descriptor, "wb") as output:
                output.write(Fernet.generate_key())
                output.flush()
                os.fsync(output.fileno())
        _private_file(self.key_path)
        try:
            return Fernet(self.key_path.read_bytes())
        except (ValueError, TypeError):
            raise ValueError("account_vault_key_invalid") from None

    def _read(self) -> dict:
        if not self.path.exists():
            return {"version": 1, "credentials": {}, "settings": {}}
        _private_file(self.path)
        try:
            data = json.loads(self._cipher().decrypt(self.path.read_bytes()))
            if data.get("version") != 1 or not isinstance(data.get("credentials"), dict):
                raise ValueError
            return data
        except Exception:
            raise ValueError("account_vault_unreadable") from None

    def _write(self, data: dict) -> None:
        encrypted = self._cipher(create=True).encrypt(json.dumps(data, separators=(",", ":")).encode())
        descriptor, temporary = tempfile.mkstemp(prefix=".vault-", dir=self.directory)
        try:
            with os.fdopen(descriptor, "wb") as output:
                output.write(encrypted)
                output.flush()
                os.fsync(output.fileno())
            os.replace(temporary, self.path)
        finally:
            Path(temporary).unlink(missing_ok=True)

    def load(self, tenant_host: str, email: str, *, namespace: str = "") -> CredentialRecord | None:
        with self._locked():
            row = self._read()["credentials"].get(username(tenant_host, email, namespace=namespace))
        if row is None:
            return None
        try:
            if row["state"] not in {"pending", "verified", "active"}:
                raise ValueError
            return CredentialRecord(SecretPassword(row["password"]), row["state"], bool(row["signup_submitted"]),
                                    int(row["signup_attempts"]), row["requested_at"], row["job_url"])
        except (KeyError, TypeError, ValueError):
            raise ValueError("account_credential_record_invalid") from None

    def save(self, tenant_host: str, email: str, record: CredentialRecord, *, namespace: str = "") -> None:
        if record.state not in {"pending", "verified", "active"} or not 0 <= record.signup_attempts <= 2:
            raise ValueError("account_credential_record_invalid")
        with self._locked(write=True):
            data = self._read()
            data["credentials"][username(tenant_host, email, namespace=namespace)] = {
                "password": record.password.reveal(), "state": record.state,
                "signup_submitted": record.signup_submitted, "signup_attempts": record.signup_attempts,
                "requested_at": record.requested_at, "job_url": record.job_url,
            }
            self._write(data)

    def forget(self, tenant_host: str, email: str, *, namespace: str = "") -> None:
        with self._locked():
            data = self._read()
            if data["credentials"].pop(username(tenant_host, email, namespace=namespace), None) is not None:
                self._write(data)

    def load_settings(self, name: str) -> dict | None:
        with self._locked():
            return self._read().get("settings", {}).get(name)

    def _read_only(self) -> dict:
        """Inspect an atomic vault snapshot without creating a lock or key."""
        if self.directory.exists() or self.directory.is_symlink():
            info = self.directory.lstat()
            if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
                    or stat.S_IMODE(info.st_mode) != 0o700):
                raise ValueError("account_vault_directory_invalid")
        if self.key_path.exists() or self.key_path.is_symlink():
            self._cipher()
        return self._read()

    def is_available(self) -> bool:
        """Report whether existing local vault state is readable, without writes."""
        try:
            self._read_only()
            return True
        except (OSError, ValueError, RuntimeError):
            return False

    def inspect_settings(self, name: str) -> dict | None:
        """Read settings without provisioning local files or using a keychain."""
        return self._read_only().get("settings", {}).get(name)

    def save_settings(self, name: str, settings: Mapping[str, object]) -> None:
        with self._locked(write=True):
            data = self._read()
            data.setdefault("settings", {})[name] = dict(settings)
            self._write(data)


def save_password(tenant_host: str, email: str, password: SecretPassword, *, store: CredentialStore | None = None,
                  namespace: str = "") -> None:
    (store or FileCredentialStore()).save(tenant_host, email, CredentialRecord(password, state="active"), namespace=namespace)


def load_password(tenant_host: str, email: str, *, store: CredentialStore | None = None,
                  namespace: str = "") -> SecretPassword | None:
    value = (store or FileCredentialStore()).load(tenant_host, email, namespace=namespace)
    return value.password if value is not None else None


def get_or_create_password(tenant_host: str, email: str, policy: PasswordPolicy | Mapping[str, object] | None = None,
                           *, store: CredentialStore | None = None, namespace: str = "") -> SecretPassword:
    store = store or FileCredentialStore()
    existing = load_password(tenant_host, email, store=store, namespace=namespace)
    if existing is not None:
        return existing
    password = generate_password(policy)
    store.save(tenant_host, email, CredentialRecord(password), namespace=namespace)
    return password


def forget_password(tenant_host: str, email: str, *, store: CredentialStore | None = None, namespace: str = "") -> None:
    (store or FileCredentialStore()).forget(tenant_host, email, namespace=namespace)
