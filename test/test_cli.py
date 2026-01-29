"""Tests for CLI module."""

import subprocess
import sys

import pytest

from tab_util.io_utils import read_table


def run_cli(*args):
    """Run tab_util CLI and return the result."""
    result = subprocess.run(
        [sys.executable, "-m", "tab_util", *args],
        capture_output=True,
        text=True,
    )
    return result


class TestCLIView:
    def test_view_command(self, tmp_path):
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("a,b,c\n1,2,3\n")

        result = run_cli("view", str(csv_file))

        assert result.returncode == 0
        assert "a" in result.stdout
        assert "b" in result.stdout
        assert "c" in result.stdout


class TestCLIKeepCols:
    def test_keep_cols_command(self, tmp_path):
        input_file = tmp_path / "input.csv"
        output_file = tmp_path / "output.csv"
        input_file.write_text("a,b,c\n1,2,3\n")

        result = run_cli(
            "keep_cols", str(input_file), str(output_file), "--columns", "a", "c"
        )

        assert result.returncode == 0
        df = read_table(output_file)
        assert df.columns == ["a", "c"]


class TestCLIDropCols:
    def test_drop_cols_command(self, tmp_path):
        input_file = tmp_path / "input.csv"
        output_file = tmp_path / "output.csv"
        input_file.write_text("a,b,c\n1,2,3\n")

        result = run_cli(
            "drop_cols", str(input_file), str(output_file), "--columns", "b"
        )

        assert result.returncode == 0
        df = read_table(output_file)
        assert df.columns == ["a", "c"]


class TestCLIRenameCols:
    def test_rename_cols_command(self, tmp_path):
        input_file = tmp_path / "input.csv"
        output_file = tmp_path / "output.csv"
        input_file.write_text("a,b\n1,2\n")

        result = run_cli(
            "rename_cols",
            str(input_file),
            str(output_file),
            "--old-names",
            "a",
            "b",
            "--new-names",
            "x",
            "y",
        )

        assert result.returncode == 0
        df = read_table(output_file)
        assert df.columns == ["x", "y"]


class TestCLIFilterRows:
    def test_filter_rows_command(self, tmp_path):
        input_file = tmp_path / "input.csv"
        output_file = tmp_path / "output.csv"
        input_file.write_text("a,b\n1,x\n2,y\n3,z\n")

        result = run_cli(
            "filter_rows",
            str(input_file),
            str(output_file),
            "--column",
            "a",
            "--op",
            "gt",
            "--value",
            "1",
        )

        assert result.returncode == 0
        df = read_table(output_file)
        assert df["a"].to_list() == [2, 3]


class TestCLIConcat:
    def test_concat_command(self, tmp_path):
        file1 = tmp_path / "file1.csv"
        file2 = tmp_path / "file2.csv"
        output_file = tmp_path / "output.csv"
        file1.write_text("a,b\n1,2\n")
        file2.write_text("a,b\n3,4\n")

        result = run_cli(
            "concat",
            str(file1),
            str(file2),
            str(output_file),
            "--how",
            "vertical",
        )

        assert result.returncode == 0
        df = read_table(output_file)
        assert len(df) == 2
        assert df["a"].to_list() == [1, 3]


class TestCLIJoin:
    def test_join_command(self, tmp_path):
        left = tmp_path / "left.csv"
        right = tmp_path / "right.csv"
        output_file = tmp_path / "output.csv"
        left.write_text("id,val\n1,x\n2,y\n")
        right.write_text("id,name\n1,alice\n3,bob\n")

        result = run_cli(
            "join",
            str(left),
            str(right),
            str(output_file),
            "--left-on",
            "id",
            "--right-on",
            "id",
            "--how",
            "left",
        )

        assert result.returncode == 0
        df = read_table(output_file)
        assert len(df) == 2


class TestCLIGroupby:
    def test_groupby_command(self, tmp_path):
        input_file = tmp_path / "input.csv"
        output_file = tmp_path / "output.csv"
        input_file.write_text("group,value\na,10\na,20\nb,30\n")

        result = run_cli(
            "groupby",
            str(input_file),
            "group",
            str(output_file),
            "--columns",
            "value",
            "--rules",
            "sum",
        )

        assert result.returncode == 0
        df = read_table(output_file)
        assert len(df) == 2


class TestCLIHelp:
    def test_main_help(self):
        result = run_cli("--help")

        assert result.returncode == 0
        assert "tab_util" in result.stdout
        assert "view" in result.stdout
        assert "keep_cols" in result.stdout

    def test_subcommand_help(self):
        result = run_cli("view", "--help")

        assert result.returncode == 0
        assert "input_file" in result.stdout


class TestCLIErrors:
    def test_missing_required_argument(self, tmp_path):
        input_file = tmp_path / "input.csv"
        output_file = tmp_path / "output.csv"
        input_file.write_text("a,b\n1,2\n")

        result = run_cli("keep_cols", str(input_file), str(output_file))

        assert result.returncode != 0
        assert "required" in result.stderr.lower()

    def test_invalid_subcommand(self):
        result = run_cli("invalid_command")

        assert result.returncode != 0
