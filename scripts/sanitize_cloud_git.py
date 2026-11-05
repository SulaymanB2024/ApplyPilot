"""Isolate a reviewed orphan transport in its disposable Cloud Git directory.

CLI is Linux-only. Tests call this on repositories they create under Projects.
No source file is written; no shared/external Git store is queried or removed.
"""
from __future__ import annotations

import argparse
import configparser
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path


class IsolationError(ValueError):
    pass


def require(condition: bool, code: str) -> None:
    if not condition:
        raise IsolationError(code)


def git(root: Path, *args: str) -> bytes:
    require(not any(name.startswith("GIT_") and name != "GIT_PAGER" for name in os.environ), "external_git_environment")
    env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
           "GIT_TERMINAL_PROMPT": "0", "GIT_NO_REPLACE_OBJECTS": "1", "GIT_NO_LAZY_FETCH": "1",
           "GIT_PAGER": "cat"}
    command = ["git", "--no-pager", "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false",
               "-c", "init.templateDir=", "-c", "gc.auto=0", "-c", "maintenance.auto=false",
               "-C", str(root), *args]
    try:
        return subprocess.check_output(command, env=env, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        raise IsolationError("git_operation_failed") from None


def walk_error(error: OSError) -> None:
    raise IsolationError("inventory_unreadable") from error


def git_store_boundary(dotgit: Path) -> bool:
    # Check local metadata BEFORE Git can follow alternates, includes or stores.
    forbidden = ("commondir", "gitdir", "config.worktree", "shallow", "info/grafts",
                 "objects/info/alternates", "objects/info/http-alternates", "worktrees")
    require(not any((dotgit / path).exists() or (dotgit / path).is_symlink()
                    for path in forbidden), "unsupported_git_store")
    for directory, dirs, files in os.walk(dotgit, followlinks=False, onerror=walk_error):
        for name in dirs + files:
            path = Path(directory) / name
            require(not path.is_symlink(), "git_metadata_symlink")
            require(not name.endswith(".promisor"), "unsupported_git_store")
    config = configparser.RawConfigParser(strict=True, allow_no_value=True)
    try:
        config.read_string((dotgit / "config").read_text())
    except (configparser.Error, UnicodeError):
        raise IsolationError("unsupported_git_config") from None
    safe_core = {"repositoryformatversion", "filemode", "bare", "logallrefupdates",
                 "ignorecase", "precomposeunicode"}
    rebuild = False
    for section in config.sections():
        name = section.split(" ", 1)[0].lower()
        keys = set(config[section])
        if name == "core":
            require(keys <= safe_core, "unsupported_git_config")
            require(config[section].get("bare", "false") == "false", "unsupported_git_config")
            require(config[section].get("repositoryformatversion", "0") == "0", "unsupported_git_config")
        elif name == "remote":
            require(keys <= {"url", "fetch"}, "unsupported_git_config")
            rebuild = True  # Do not leave a full-repository fetch route to a provider.
        elif name == "branch":
            require(keys <= {"remote", "merge"}, "unsupported_git_config")
            rebuild = True
        elif name == "gc":
            require(keys == {"auto"} and config[section].get("auto") == "0", "unsupported_git_config")
        else:
            raise IsolationError("unsupported_git_config")
    return rebuild


def inventory(root: Path, head: str) -> dict[str, int]:
    reachable = {line.split(b" ", 1)[0] for line in git(root, "rev-list", "--objects", head).splitlines()}
    actual = set(git(root, "cat-file", "--batch-all-objects", "--batch-check=%(objectname)").splitlines())
    refs = git(root, "for-each-ref", "--format=%(objectname)").splitlines()
    reflogs = git(root, "reflog", "show", "--all", "--format=%H").splitlines()
    require(actual == reachable, "extra_or_missing_git_objects")
    require(bool(refs) and set(refs) == {head.encode()}, "foreign_git_refs")
    require(set(reflogs) <= {head.encode()}, "foreign_git_reflog")
    for path in (root / ".git" / "logs").rglob("*"):
        if path.is_file():
            for line in path.read_bytes().splitlines():
                ids = line.split(b" ", 2)[:2]
                require(len(ids) == 2 and set(ids) <= {b"0" * 40, head.encode()}, "foreign_git_reflog")
    require(git(root, "rev-list", "--parents", "--all").splitlines() == [head.encode()],
            "foreign_commit_history")
    return {"objects": len(actual), "refs": len(refs), "reflog_entries": len(reflogs)}


def source_inventory(root: Path, head: str, exclude: tuple[Path, ...] = ()) -> int:
    expected = {}
    for entry in git(root, "ls-tree", "-rz", head).split(b"\0"):
        if not entry:
            continue
        metadata, name = entry.split(b"\t", 1)
        mode, kind, oid = metadata.split()
        require(kind == b"blob" and mode in {b"100644", b"100755"}, "unsupported_source_mode")
        expected[os.fsdecode(name)] = (mode, oid)
    expected_dirs = {parent.as_posix() for name in expected for parent in Path(name).parents
                     if parent.as_posix() != "."}
    actual = set()
    for directory, dirs, files in os.walk(root, followlinks=False, onerror=walk_error):
        parent = Path(directory)
        if parent == root:
            dirs[:] = [name for name in dirs if name != ".git" and parent / name not in exclude]
        for name in dirs:
            path = parent / name
            require(not path.is_symlink(), "source_symlink")
            require(path.relative_to(root).as_posix() in expected_dirs, "foreign_worktree_directory")
        for name in files:
            path = parent / name
            require(not path.is_symlink(), "source_symlink")
            relative = path.relative_to(root).as_posix()
            require(relative in expected, "foreign_or_missing_worktree_files")
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            try:
                info = os.fstat(fd)
                require(stat.S_ISREG(info.st_mode), "source_not_regular")
                mode, oid = expected[relative]
                require(bool(info.st_mode & stat.S_IXUSR) == (mode == b"100755"), "source_mode_mismatch")
                digest = hashlib.sha1(b"blob " + str(info.st_size).encode() + b"\0")
                while chunk := os.read(fd, 1024 * 1024):
                    digest.update(chunk)
                require(digest.hexdigest().encode() == oid, "source_bytes_mismatch")
            finally:
                os.close(fd)
            actual.add(relative)
    require(actual == set(expected), "foreign_or_missing_worktree_files")
    return len(actual)


def sanitize(root: Path, head: str, tree: str) -> dict[str, object]:
    require(re.fullmatch(r"[0-9a-f]{40}", head) is not None, "invalid_head")
    require(re.fullmatch(r"[0-9a-f]{40}", tree) is not None, "invalid_tree")
    require(not any(name.startswith("GIT_") and name != "GIT_PAGER" for name in os.environ), "external_git_environment")
    root = root.resolve(strict=True)
    dotgit = root / ".git"
    require(dotgit.is_dir() and not dotgit.is_symlink(), "git_dir_not_disposable_local_dir")
    force_rebuild = git_store_boundary(dotgit)
    common = Path(os.fsdecode(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")).strip())
    actual_dir = Path(os.fsdecode(git(root, "rev-parse", "--absolute-git-dir")).strip())
    require(common.resolve() == dotgit.resolve() == actual_dir.resolve(), "shared_or_external_git_dir")
    top = Path(os.fsdecode(git(root, "rev-parse", "--show-toplevel")).strip())
    require(top.resolve() == root, "external_worktree")
    require(git(root, "rev-parse", "HEAD").strip() == head.encode(), "head_mismatch")
    require(git(root, "rev-parse", "HEAD^{tree}").strip() == tree.encode(), "tree_mismatch")
    require(git(root, "rev-list", "--parents", "-n", "1", "HEAD").strip() == head.encode(),
            "transport_has_parents")
    files = source_inventory(root, head)
    try:
        counts = inventory(root, head)
        if not force_rebuild:
            return {"head": head, "tree": tree, "rebuilt": False, "files": files, **counts}
    except IsolationError:
        pass

    # Backup is a reserved sibling of .git, OUTSIDE automatic scratch cleanup.
    # A failed restoration leaves it intact and the operation fails closed.
    with tempfile.TemporaryDirectory(prefix=".applypilot-isolate-", dir=root) as temporary:
        scratch = Path(temporary)
        bundle = scratch / "transport.bundle"
        clean = scratch / "clean"
        clean.mkdir()
        git(root, "bundle", "create", str(bundle), "HEAD")
        git(clean, "init", "--quiet")
        git(clean, "fetch", "--quiet", "--no-tags", str(bundle), "HEAD")
        git(clean, "update-ref", "refs/heads/work", head)
        git(clean, "symbolic-ref", "HEAD", "refs/heads/work")
        git(clean, "read-tree", head)
        inventory(clean, head)
        require(git(clean, "rev-parse", "HEAD^{tree}").strip() == tree.encode(), "rebuilt_tree_mismatch")
        backup = Path(tempfile.mkdtemp(prefix=".applypilot-old-git-", dir=root))
        moved = False
        try:
            dotgit.rename(backup)
            moved = True
            try:
                (clean / ".git").rename(dotgit)
                git_store_boundary(dotgit)
                inventory(root, head)
                require(source_inventory(root, head, (scratch, backup)) == files,
                        "rebuilt_source_inventory_changed")
            except (IsolationError, OSError):
                try:
                    if dotgit.exists():
                        dotgit.rename(clean / ".git")
                    backup.rename(dotgit)
                except OSError:
                    raise IsolationError("git_restore_failed_backup_retained") from None
                raise IsolationError("git_swap_or_validation_failed_restored") from None
            # Only a verified successful swap authorizes deletion of the old Git.
            shutil.rmtree(backup)
        finally:
            if not moved:
                backup.rmdir()  # Only our unused, empty reservation.
        bundle.unlink()
        clean.rmdir()
    counts = inventory(root, head)
    require(source_inventory(root, head) == files, "rebuilt_source_inventory_changed")
    return {"head": head, "tree": tree, "rebuilt": True, "files": files, **counts}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--expected-head", required=True)
    parser.add_argument("--expected-tree", required=True)
    args = parser.parse_args()
    try:
        require(sys.platform == "linux", "cloud_linux_only")
        require(args.root.is_absolute(), "absolute_disposable_root_required")
        result = sanitize(args.root, args.expected_head, args.expected_tree)
    except (IsolationError, OSError):
        print("Cloud Git isolation failed; no prediction is authorized.", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
