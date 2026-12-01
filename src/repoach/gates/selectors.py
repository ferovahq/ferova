"""Promised-test selectors in every supported form (SP-UNIVERSAL-GATES G8).

A plan promises tests by selector.  The supported forms are:

* pytest — ``tests/x.py::test_y`` (class segments allowed);
* Vitest — ``src/x.test.ts > name`` (``describe > it`` chains allowed;
  ``::`` accepted as the separator too);
* Go — ``./pkg -run TestY``;
* Rust — ``cargo test module::test_name``;
* declared command — ``cmd:<name>``, where ``<name>`` is a key of the
  project's ``[commands]`` table in ``repoach.toml``; a plan can never
  carry a free-form command line, only point at one the project wrote.

A string of any other form parses to ``None``: callers treat it as not
applicable, never as verified.  A ``cmd:`` naming a command the project
did not declare parses, but is never present and never runs green.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path, PurePosixPath

from ..core.logging import get_logger
from . import typescript as ts
from .commands import run_argv, run_command
from .config import GatesConfig, load_gates_config

_log = get_logger(__name__)

_JS_TEST_SUFFIXES: tuple[str, ...] = (".ts", ".tsx", ".js", ".jsx", ".mts", ".cts", ".mjs", ".cjs")
"""Suffixes a Vitest test file may carry."""

_COMMAND_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
"""The ``<name>`` of a ``cmd:<name>`` selector: one ``[commands]`` key."""

_GO_RE = re.compile(r"^(?P<pkg>\.{1,2}(?:/[^\s]*)?)\s+-run\s+(?P<name>\S+)$")
"""``./pkg -run TestY`` (also ``./...``)."""

_CARGO_RE = re.compile(r"cargo\s+test\s+(?P<name>[A-Za-z_]\w*(?:::[A-Za-z_]\w*)*)")
"""A Cargo test-harness name, without Cargo or harness flags."""


class SelectorKind(StrEnum):
    """The test runner a selector addresses."""

    PYTEST = "pytest"
    VITEST = "vitest"
    GO = "go"
    CARGO = "cargo"
    COMMAND = "cmd"


@dataclass(frozen=True)
class TestSelector:
    """One parsed promised-test selector.

    Attributes:
        kind: The runner.
        raw: The selector as written.
        file: Repo-relative test file (Go: the package directory;
            ``cmd``: empty).
        names: Name segments after the file (``describe``/``it`` chain,
            pytest class/function), empty for a whole-file selector.
        command: The ``[commands]`` key a ``cmd:`` selector names.
    """

    __test__ = False

    kind: SelectorKind
    raw: str
    file: str = ""
    names: tuple[str, ...] = ()
    command: str = ""

    @property
    def name(self) -> str:
        """The trailing (most specific) name, empty for a whole-file selector."""
        return self.names[-1] if self.names else ""


def is_js_test_file(path: str) -> bool:
    """Whether ``path`` names a JS/TS test file (``*.test.*``, ``*.spec.*``, ``__tests__/``)."""
    pure = PurePosixPath(path)
    if pure.suffix not in _JS_TEST_SUFFIXES:
        return False
    stem = pure.name[: -len(pure.suffix)]
    return stem.endswith((".test", ".spec")) or "__tests__" in pure.parts


def parse_selector(text: str) -> TestSelector | None:
    """Parse a promised-test selector.

    Args:
        text: The selector as written in the plan or spec.

    Returns:
        The :class:`TestSelector`, or ``None`` for an unknown form (and
        for any selector starting with ``-``, which would act as a flag).
    """
    raw = text.strip()
    if not raw or raw.startswith("-"):
        return None
    if raw.startswith("cmd:"):
        name = raw[len("cmd:") :].strip()
        if not _COMMAND_NAME_RE.match(name):
            return None
        return TestSelector(SelectorKind.COMMAND, raw, command=name)
    go = _GO_RE.match(raw)
    if go:
        return TestSelector(SelectorKind.GO, raw, file=go.group("pkg"), names=(go.group("name"),))
    cargo = _CARGO_RE.fullmatch(raw)
    if cargo:
        return TestSelector(SelectorKind.CARGO, raw, names=(cargo.group("name"),))
    if " > " in raw:
        file_part, *names = (part.strip() for part in raw.split(" > "))
    elif "::" in raw:
        file_part, *names = (part.strip() for part in raw.split("::"))
    else:
        file_part, names = raw, []
    if any(not name for name in names) or " " in file_part:
        return None
    if file_part.endswith(".py"):
        if " > " in raw:
            return None
        return TestSelector(SelectorKind.PYTEST, raw, file=file_part, names=tuple(names))
    if is_js_test_file(file_part):
        return TestSelector(SelectorKind.VITEST, raw, file=file_part, names=tuple(names))
    return None


def promised_file(text: str) -> str | None:
    """Return the test file a selector promises, ``None`` when it names no file.

    Go, Cargo and ``cmd:`` selectors do not name a specific test file.
    """
    parsed = parse_selector(text)
    if parsed is not None and parsed.kind in (
        SelectorKind.GO,
        SelectorKind.CARGO,
        SelectorKind.COMMAND,
    ):
        return None
    return selector_file(text)


def undeclared_command_reason(selector: TestSelector, config: GatesConfig) -> str | None:
    """Return why a ``cmd:`` selector cannot run, ``None`` when it names a declared command."""
    if selector.kind is not SelectorKind.COMMAND:
        return None
    if selector.command in config.named_commands:
        return None
    declared = ", ".join(sorted(config.named_commands)) or "none"
    return (
        f"{selector.raw}: command {selector.command!r} is not declared in "
        f"[commands] of repoach.toml (declared: {declared})"
    )


def selector_file(text: str) -> str:
    """Return the file part of a selector (the raw text's ``::`` head when unparseable)."""
    parsed = parse_selector(text)
    if parsed is not None and parsed.file:
        return parsed.file
    return text.split("::", 1)[0]


def _cargo_test_present(root: Path, name: str) -> bool:
    """Look for a Rust test declaration by its trailing name without running Cargo.

    Only the function name is matched; the module path is ignored. Sources
    under ``target/`` or a dot directory, symlinked sources and unreadable
    sources are skipped. An attribute between ``#[test]`` and ``fn`` is
    matched token by token (plain characters, string literals, one level of
    brackets), so a hostile source cannot make the search backtrack
    exponentially.
    """
    pattern = re.compile(
        r"(?m)^[ \t]*#\[\s*(?:\w+::)*test\s*(?:\([^\n]*\))?\s*\]"
        r'\s*(?:(?:#\[(?:[^\[\]"\n]|"(?:[^"\\\n]|\\.)*"|\[[^\[\]\n]*\])*\]|//[^\n]*\n)\s*)*'
        r"(?:pub(?:\s*\([^)\n]*\))?\s+)?(?:async\s+)?fn\s+" + re.escape(name) + r"\s*\("
    )
    for directory, dirs, files in os.walk(root):
        dirs[:] = [entry for entry in dirs if entry != "target" and not entry.startswith(".")]
        for filename in files:
            source = Path(directory) / filename
            if source.suffix != ".rs" or source.is_symlink() or not source.is_file():
                continue
            try:
                text = source.read_text(encoding="utf-8", errors="replace")
            except OSError as exc:
                _log.debug("gates.cargo_selector_read_failed", path=str(source), error=str(exc))
                continue
            if pattern.search(text):
                return True
    return False


def selector_present(root: Path, selector: TestSelector, config: GatesConfig | None = None) -> bool:
    """Whether a non-pytest selector's file and test name exist at head.

    Args:
        root: The project root.
        selector: A parsed Vitest, Go, Cargo or ``cmd`` selector (pytest
            selectors are judged by :func:`repoach.review.spec_gate.promised_present`).
        config: The project configuration; read from ``root`` when omitted.

    Returns:
        Vitest: the file exists and declares ``it``/``test``/``describe``
        with the trailing name.  Go: a ``*_test.go`` in the package
        declares ``func <name>(``. Cargo: a Rust source declares a test
        function with the trailing name. ``cmd``: the name is a key of the
        project's ``[commands]``.  Pytest selectors return False here.
    """
    if selector.kind is SelectorKind.VITEST:
        target = root / selector.file
        if not target.is_file():
            return False
        if not selector.names:
            return True
        source = target.read_text(encoding="utf-8", errors="replace")
        pattern = (
            r"\b(?:it|test|describe)(?:\.\w+)*\s*\(\s*(['\"`])" + re.escape(selector.name) + r"\1"
        )
        return re.search(pattern, source) is not None
    if selector.kind is SelectorKind.GO:
        package = root / (selector.file.removesuffix("...").rstrip("/") or ".")
        pattern = re.compile(r"(?m)^func\s+" + re.escape(selector.name) + r"\s*\(")
        return any(
            pattern.search(path.read_text(encoding="utf-8", errors="replace"))
            for path in package.glob("*_test.go")
        )
    if selector.kind is SelectorKind.CARGO:
        return _cargo_test_present(root, selector.name.rsplit("::", 1)[-1])
    if selector.kind is SelectorKind.COMMAND:
        resolved = config if config is not None else load_gates_config(root)
        return undeclared_command_reason(selector, resolved) is None
    return False


def run_selector(root: Path, selector: TestSelector, config: GatesConfig) -> tuple[bool, str]:
    """Run one non-pytest selector with its own runner.

    Args:
        root: The project root.
        selector: A parsed Vitest, Go, Cargo or ``cmd`` selector.
        config: The project configuration (timeout, declared commands).

    Returns:
        ``(passed, tail)``; a missing runner binary is red with
        ``command not found`` / ``binary not found``; a ``cmd:`` naming
        an undeclared command is red with that reason and runs nothing.
    """
    if selector.kind is SelectorKind.COMMAND:
        reason = undeclared_command_reason(selector, config)
        if reason is not None:
            return False, reason
        command = config.named_commands[selector.command]
        result = run_command(command, root=root, timeout_s=config.timeout_s)
        return result.passed, result.tail
    if selector.kind is SelectorKind.GO:
        argv = ["go", "test", selector.file, "-run", f"^{selector.name}$"]
        result = run_argv(argv, cwd=root, timeout_s=config.timeout_s)
        return result.passed, result.tail
    if selector.kind is SelectorKind.CARGO:
        argv = ["cargo", "test", "--workspace", selector.name, "--", "--exact"]
        result = run_argv(argv, cwd=root, timeout_s=config.timeout_s)
        if result.passed and not re.search(
            r"(?m)^test result: ok\. [1-9][0-9]* passed\b", result.stdout
        ):
            return False, f"{result.tail}\nno passing Cargo test matched {selector.name!r}"
        return result.passed, result.tail
    if selector.kind is SelectorKind.VITEST:
        target = root / selector.file
        package = ts.package_dir(root, target.resolve())
        binary = ts.node_bin(root, package, "vitest")
        if binary is None:
            return False, f"{selector.raw}: binary not found: vitest"
        argv = [binary, "run", ts.relative_posix(target, package)]
        if selector.names:
            argv += ["-t", " ".join(selector.names)]
        result = run_argv(argv, cwd=package, timeout_s=config.timeout_s)
        return result.passed, result.tail
    return False, f"{selector.raw}: pytest selectors run through the pytest runner"


def run_selectors(root: Path, selectors: list[str], config: GatesConfig) -> tuple[bool, str]:
    """Run every non-pytest selector; red on the first failure or unknown form.

    Args:
        root: The project root.
        selectors: Raw selectors (pytest ones are refused — the caller
            runs them through pytest).
        config: The project configuration.

    Returns:
        ``(passed, tail)``.
    """
    tails: list[str] = []
    for raw in selectors:
        selector = parse_selector(raw)
        if selector is None:
            return False, f"not applicable: unknown selector form {raw!r}"
        passed, tail = run_selector(root, selector, config)
        tails.append(tail)
        if not passed:
            return False, tail
    return True, "\n".join(tails)


__all__ = [
    "SelectorKind",
    "TestSelector",
    "is_js_test_file",
    "parse_selector",
    "promised_file",
    "run_selector",
    "run_selectors",
    "selector_file",
    "selector_present",
    "undeclared_command_reason",
]
