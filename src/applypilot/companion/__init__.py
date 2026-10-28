# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Authenticated, loopback-only browser companion service."""

from .server import CompanionServer, create_server, serve

__all__ = ["CompanionServer", "create_server", "serve"]
