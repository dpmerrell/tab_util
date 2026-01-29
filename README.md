# `tab_util`

A Python package containing a suite of command line tools for operating on data stored in tabular files (CSV, TSV, etc.)

A wrapper over the [polars](https://pola.rs/) package.

# Installation

Requires python>=3.13.

Clone this repository and install via pip:
```bash
git clone git@github.com:dpmerrell/tab_util.git
cd tab_util
pip install -e .
```

# Basic usage

The `tab_util` Python package provides a `tab_util` terminal command for operating on tabular files.

The user chooses one of many subcommands to run:

* `view`: print a summary of the tabular file.
* `keep_cols`: keep only the specified columns of a tabular file
* `drop_cols`: drop the specified columns of a tabular file
* `rename_cols`: rename one or more columns of the tabular file
* `filter_rows`: keep a subset of a tabular file, according to filtering criteria on a column
* `concat`: concatenate two or more tabular files.
* `join`: join two tabular files on specified columns
* `groupby`: groupby one column; aggregate other specified columns by corresponding rules (e.g., `mean`, `median`)

These commands generally operate on inputs without modifying them; and write their results to a new, specified, tabular file (e.g., a CSV or TSV).

Some example usage:
```bash
# Print a summary of this TSV file to stdout
tab_util view my_file.tsv

# Concatenate two files:
tab_util concat my_file_1.tsv my_file_2.tsv my_file_concat.tsv --how vertical

# Join two files:
tab_util join transactions.csv customers.csv transactions_w_customer_attrs.csv --left-on customer_id --right-on customer_id --how left

# Use groupby to compute customer-level quantities from transactions:
# customers' mean transaction amount and latest transaction date
tab_util groupby transactions.csv customer_id customer_transaction_stats.csv --columns amount date --rules mean max

```

