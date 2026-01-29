"""Command implementations for tab_util."""

import polars as pl

from tab_util.io_utils import read_table, write_table


def view(path: str) -> None:
    """Display the contents of a tabular file."""
    df = read_table(path)
    print(df)


def keep_cols(input_path: str, output_path: str, columns: list[str]) -> None:
    """Keep only the specified columns."""
    df = read_table(input_path)
    df = df.select(columns)
    write_table(df, output_path)


def drop_cols(input_path: str, output_path: str, columns: list[str]) -> None:
    """Drop the specified columns."""
    df = read_table(input_path)
    df = df.drop(columns)
    write_table(df, output_path)


def rename_cols(
    input_path: str, output_path: str, old_names: list[str], new_names: list[str]
) -> None:
    """Rename columns from old names to new names."""
    df = read_table(input_path)
    mapping = dict(zip(old_names, new_names))
    df = df.rename(mapping)
    write_table(df, output_path)


def filter_rows(
    input_path: str, output_path: str, column: str, op: str, value: str
) -> None:
    """Filter rows based on a condition."""
    df = read_table(input_path)

    col = pl.col(column)

    # Try to convert value to numeric for comparison operators
    numeric_value = None
    try:
        if "." in value:
            numeric_value = float(value)
        else:
            numeric_value = int(value)
    except ValueError:
        pass

    # Use numeric value for numeric operations if conversion succeeded
    cmp_value = numeric_value if numeric_value is not None else value

    ops = {
        "eq": col == cmp_value,
        "ne": col != cmp_value,
        "lt": col < cmp_value,
        "gt": col > cmp_value,
        "le": col <= cmp_value,
        "ge": col >= cmp_value,
        "contains": col.str.contains(value),
        "startswith": col.str.starts_with(value),
        "endswith": col.str.ends_with(value),
    }

    if op not in ops:
        raise ValueError(f"Unknown operator: {op}. Valid operators: {list(ops.keys())}")

    df = df.filter(ops[op])
    write_table(df, output_path)


def concat(input_paths: list[str], output_path: str, how: str) -> None:
    """Concatenate multiple files."""
    dfs = [read_table(p) for p in input_paths]
    result = pl.concat(dfs, how=how)
    write_table(result, output_path)


def join(
    left_path: str,
    right_path: str,
    output_path: str,
    left_on: str,
    right_on: str,
    how: str,
) -> None:
    """Join two tables."""
    left = read_table(left_path)
    right = read_table(right_path)
    result = left.join(right, left_on=left_on, right_on=right_on, how=how)
    write_table(result, output_path)


def groupby(
    input_path: str,
    group_column: str,
    output_path: str,
    columns: list[str],
    rules: list[str],
) -> None:
    """Group by a column and aggregate others."""
    df = read_table(input_path)

    if len(columns) != len(rules):
        raise ValueError("Number of columns must match number of rules")

    agg_funcs = {
        "mean": lambda c: pl.col(c).mean(),
        "median": lambda c: pl.col(c).median(),
        "sum": lambda c: pl.col(c).sum(),
        "min": lambda c: pl.col(c).min(),
        "max": lambda c: pl.col(c).max(),
        "count": lambda c: pl.col(c).count(),
        "first": lambda c: pl.col(c).first(),
        "last": lambda c: pl.col(c).last(),
    }

    aggregations = []
    for col, rule in zip(columns, rules):
        if rule not in agg_funcs:
            raise ValueError(
                f"Unknown aggregation: {rule}. Valid: {list(agg_funcs.keys())}"
            )
        aggregations.append(agg_funcs[rule](col))

    result = df.group_by(group_column).agg(aggregations)
    write_table(result, output_path)
