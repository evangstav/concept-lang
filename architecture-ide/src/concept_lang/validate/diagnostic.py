"""Diagnostic record emitted by every validator rule."""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel


class Diagnostic(BaseModel):
    """
    One diagnostic record produced by the validator.

    A `file=None` diagnostic is workspace-scoped (for example, a cross-file
    rule reporting that a sync references a concept that does not exist
    anywhere in the workspace).

    `line` and `column` are best-effort: they come from the AST node that
    a rule flags, and are `None` when no position is available.
    """

    severity: Literal["error", "warning", "info"]
    file: Path | None = None
    line: int | None = None
    column: int | None = None
    code: str
    message: str
