"""Main CLI for tab_util using argparse with subparsers."""

import argparse

from tab_util import commands


def main() -> None:
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        prog="tab_util",
        description="CLI tool for tabular data operations",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # view
    view_parser = subparsers.add_parser("view", help="Display file contents")
    view_parser.add_argument("input_file", help="Input file path")

    # keep_cols
    keep_parser = subparsers.add_parser("keep_cols", help="Keep only specified columns")
    keep_parser.add_argument("input_file", help="Input file path")
    keep_parser.add_argument("output_file", help="Output file path")
    keep_parser.add_argument(
        "--columns", nargs="+", required=True, help="Columns to keep"
    )

    # drop_cols
    drop_parser = subparsers.add_parser("drop_cols", help="Drop specified columns")
    drop_parser.add_argument("input_file", help="Input file path")
    drop_parser.add_argument("output_file", help="Output file path")
    drop_parser.add_argument(
        "--columns", nargs="+", required=True, help="Columns to drop"
    )

    # rename_cols
    rename_parser = subparsers.add_parser("rename_cols", help="Rename columns")
    rename_parser.add_argument("input_file", help="Input file path")
    rename_parser.add_argument("output_file", help="Output file path")
    rename_parser.add_argument(
        "--old-names", nargs="+", required=True, help="Original column names"
    )
    rename_parser.add_argument(
        "--new-names", nargs="+", required=True, help="New column names"
    )

    # filter_rows
    filter_parser = subparsers.add_parser("filter_rows", help="Filter rows by condition")
    filter_parser.add_argument("input_file", help="Input file path")
    filter_parser.add_argument("output_file", help="Output file path")
    filter_parser.add_argument("--column", required=True, help="Column to filter on")
    filter_parser.add_argument(
        "--op",
        required=True,
        choices=["eq", "ne", "lt", "gt", "le", "ge", "contains", "startswith", "endswith"],
        help="Filter operator",
    )
    filter_parser.add_argument("--value", required=True, help="Value to compare against")

    # concat
    concat_parser = subparsers.add_parser("concat", help="Concatenate files")
    concat_parser.add_argument("input_files", nargs="+", help="Input file paths")
    concat_parser.add_argument("output_file", help="Output file path")
    concat_parser.add_argument(
        "--how",
        default="vertical",
        choices=["vertical", "horizontal"],
        help="Concatenation direction",
    )

    # join
    join_parser = subparsers.add_parser("join", help="Join two tables")
    join_parser.add_argument("left_file", help="Left input file")
    join_parser.add_argument("right_file", help="Right input file")
    join_parser.add_argument("output_file", help="Output file path")
    join_parser.add_argument("--left-on", required=True, help="Left join column")
    join_parser.add_argument("--right-on", required=True, help="Right join column")
    join_parser.add_argument(
        "--how",
        default="inner",
        choices=["inner", "left", "right", "full", "cross"],
        help="Join type",
    )

    # groupby
    groupby_parser = subparsers.add_parser("groupby", help="Group by and aggregate")
    groupby_parser.add_argument("input_file", help="Input file path")
    groupby_parser.add_argument("group_column", help="Column to group by")
    groupby_parser.add_argument("output_file", help="Output file path")
    groupby_parser.add_argument(
        "--columns", nargs="+", required=True, help="Columns to aggregate"
    )
    groupby_parser.add_argument(
        "--rules",
        nargs="+",
        required=True,
        choices=["mean", "median", "sum", "min", "max", "count", "first", "last"],
        help="Aggregation rules (one per column)",
    )

    args = parser.parse_args()

    if args.command == "view":
        commands.view(args.input_file)
    elif args.command == "keep_cols":
        commands.keep_cols(args.input_file, args.output_file, args.columns)
    elif args.command == "drop_cols":
        commands.drop_cols(args.input_file, args.output_file, args.columns)
    elif args.command == "rename_cols":
        commands.rename_cols(
            args.input_file, args.output_file, args.old_names, args.new_names
        )
    elif args.command == "filter_rows":
        commands.filter_rows(
            args.input_file, args.output_file, args.column, args.op, args.value
        )
    elif args.command == "concat":
        commands.concat(args.input_files, args.output_file, args.how)
    elif args.command == "join":
        commands.join(
            args.left_file,
            args.right_file,
            args.output_file,
            args.left_on,
            args.right_on,
            args.how,
        )
    elif args.command == "groupby":
        commands.groupby(
            args.input_file,
            args.group_column,
            args.output_file,
            args.columns,
            args.rules,
        )


if __name__ == "__main__":
    main()
