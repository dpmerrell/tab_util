"""File I/O utilities for reading and writing tabular data."""

from pathlib import Path

import polars as pl


def detect_separator(path: str | Path) -> str:
    """Detect the separator based on file extension.

    Args:
        path: Path to the file.

    Returns:
        The separator character (',' for CSV, '\t' for TSV).
    """
    path = Path(path)
    if path.suffix.lower() in (".tsv", ".tab"):
        return "\t"
    return ","


def read_table(path: str | Path) -> pl.DataFrame:
    """Read a tabular file with automatic separator detection.

    Args:
        path: Path to the file.

    Returns:
        A polars DataFrame.
    """
    separator = detect_separator(path)
    return pl.read_csv(path, separator=separator)


def write_table(df: pl.DataFrame, path: str | Path) -> None:
    """Write a DataFrame to a file with automatic separator detection.

    Args:
        df: The DataFrame to write.
        path: Path to the output file.
    """
    separator = detect_separator(path)
    df.write_csv(path, separator=separator)
