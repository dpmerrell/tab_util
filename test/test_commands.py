"""Tests for commands module."""

import polars as pl
import pytest

from tab_util import commands
from tab_util.io_utils import read_table


@pytest.fixture
def sample_csv(tmp_path):
    """Create a sample CSV file for testing."""
    csv_file = tmp_path / "sample.csv"
    csv_file.write_text("a,b,c\n1,2,3\n4,5,6\n7,8,9\n")
    return csv_file


@pytest.fixture
def sample_tsv(tmp_path):
    """Create a sample TSV file for testing."""
    tsv_file = tmp_path / "sample.tsv"
    tsv_file.write_text("a\tb\tc\n1\t2\t3\n4\t5\t6\n")
    return tsv_file


class TestView:
    def test_view_csv(self, sample_csv, capsys):
        commands.view(str(sample_csv))

        captured = capsys.readouterr()
        assert "a" in captured.out
        assert "b" in captured.out
        assert "c" in captured.out

    def test_view_tsv(self, sample_tsv, capsys):
        commands.view(str(sample_tsv))

        captured = capsys.readouterr()
        assert "a" in captured.out


class TestKeepCols:
    def test_keep_single_column(self, sample_csv, tmp_path):
        output = tmp_path / "output.csv"

        commands.keep_cols(str(sample_csv), str(output), ["a"])

        df = read_table(output)
        assert df.columns == ["a"]
        assert df["a"].to_list() == [1, 4, 7]

    def test_keep_multiple_columns(self, sample_csv, tmp_path):
        output = tmp_path / "output.csv"

        commands.keep_cols(str(sample_csv), str(output), ["a", "c"])

        df = read_table(output)
        assert df.columns == ["a", "c"]
        assert df["a"].to_list() == [1, 4, 7]
        assert df["c"].to_list() == [3, 6, 9]

    def test_keep_reorders_columns(self, sample_csv, tmp_path):
        output = tmp_path / "output.csv"

        commands.keep_cols(str(sample_csv), str(output), ["c", "a"])

        df = read_table(output)
        assert df.columns == ["c", "a"]


class TestDropCols:
    def test_drop_single_column(self, sample_csv, tmp_path):
        output = tmp_path / "output.csv"

        commands.drop_cols(str(sample_csv), str(output), ["b"])

        df = read_table(output)
        assert df.columns == ["a", "c"]

    def test_drop_multiple_columns(self, sample_csv, tmp_path):
        output = tmp_path / "output.csv"

        commands.drop_cols(str(sample_csv), str(output), ["a", "c"])

        df = read_table(output)
        assert df.columns == ["b"]


class TestRenameCols:
    def test_rename_single_column(self, sample_csv, tmp_path):
        output = tmp_path / "output.csv"

        commands.rename_cols(str(sample_csv), str(output), ["a"], ["x"])

        df = read_table(output)
        assert "x" in df.columns
        assert "a" not in df.columns
        assert df["x"].to_list() == [1, 4, 7]

    def test_rename_multiple_columns(self, sample_csv, tmp_path):
        output = tmp_path / "output.csv"

        commands.rename_cols(
            str(sample_csv), str(output), ["a", "b", "c"], ["x", "y", "z"]
        )

        df = read_table(output)
        assert df.columns == ["x", "y", "z"]


class TestFilterRows:
    def test_filter_eq(self, sample_csv, tmp_path):
        output = tmp_path / "output.csv"

        commands.filter_rows(str(sample_csv), str(output), "a", "eq", "4")

        df = read_table(output)
        assert len(df) == 1
        assert df["a"].to_list() == [4]

    def test_filter_ne(self, sample_csv, tmp_path):
        output = tmp_path / "output.csv"

        commands.filter_rows(str(sample_csv), str(output), "a", "ne", "4")

        df = read_table(output)
        assert len(df) == 2
        assert df["a"].to_list() == [1, 7]

    def test_filter_lt(self, sample_csv, tmp_path):
        output = tmp_path / "output.csv"

        commands.filter_rows(str(sample_csv), str(output), "a", "lt", "4")

        df = read_table(output)
        assert df["a"].to_list() == [1]

    def test_filter_gt(self, sample_csv, tmp_path):
        output = tmp_path / "output.csv"

        commands.filter_rows(str(sample_csv), str(output), "a", "gt", "4")

        df = read_table(output)
        assert df["a"].to_list() == [7]

    def test_filter_le(self, sample_csv, tmp_path):
        output = tmp_path / "output.csv"

        commands.filter_rows(str(sample_csv), str(output), "a", "le", "4")

        df = read_table(output)
        assert df["a"].to_list() == [1, 4]

    def test_filter_ge(self, sample_csv, tmp_path):
        output = tmp_path / "output.csv"

        commands.filter_rows(str(sample_csv), str(output), "a", "ge", "4")

        df = read_table(output)
        assert df["a"].to_list() == [4, 7]

    def test_filter_contains(self, tmp_path):
        csv_file = tmp_path / "strings.csv"
        csv_file.write_text("name,value\nalice,1\nbob,2\nalbert,3\n")
        output = tmp_path / "output.csv"

        commands.filter_rows(str(csv_file), str(output), "name", "contains", "al")

        df = read_table(output)
        assert df["name"].to_list() == ["alice", "albert"]

    def test_filter_startswith(self, tmp_path):
        csv_file = tmp_path / "strings.csv"
        csv_file.write_text("name,value\nalice,1\nbob,2\nalbert,3\n")
        output = tmp_path / "output.csv"

        commands.filter_rows(str(csv_file), str(output), "name", "startswith", "al")

        df = read_table(output)
        assert df["name"].to_list() == ["alice", "albert"]

    def test_filter_endswith(self, tmp_path):
        csv_file = tmp_path / "strings.csv"
        csv_file.write_text("name,value\nalice,1\nbob,2\nalbert,3\n")
        output = tmp_path / "output.csv"

        commands.filter_rows(str(csv_file), str(output), "name", "endswith", "b")

        df = read_table(output)
        assert df["name"].to_list() == ["bob"]

    def test_filter_invalid_operator(self, sample_csv, tmp_path):
        output = tmp_path / "output.csv"

        with pytest.raises(ValueError, match="Unknown operator"):
            commands.filter_rows(str(sample_csv), str(output), "a", "invalid", "1")


class TestConcat:
    def test_concat_vertical(self, tmp_path):
        file1 = tmp_path / "file1.csv"
        file2 = tmp_path / "file2.csv"
        file1.write_text("a,b\n1,2\n")
        file2.write_text("a,b\n3,4\n")
        output = tmp_path / "output.csv"

        commands.concat([str(file1), str(file2)], str(output), "vertical")

        df = read_table(output)
        assert len(df) == 2
        assert df["a"].to_list() == [1, 3]
        assert df["b"].to_list() == [2, 4]

    def test_concat_horizontal(self, tmp_path):
        file1 = tmp_path / "file1.csv"
        file2 = tmp_path / "file2.csv"
        file1.write_text("a,b\n1,2\n")
        file2.write_text("c,d\n3,4\n")
        output = tmp_path / "output.csv"

        commands.concat([str(file1), str(file2)], str(output), "horizontal")

        df = read_table(output)
        assert df.columns == ["a", "b", "c", "d"]
        assert len(df) == 1

    def test_concat_multiple_files(self, tmp_path):
        files = []
        for i in range(3):
            f = tmp_path / f"file{i}.csv"
            f.write_text(f"x\n{i}\n")
            files.append(str(f))
        output = tmp_path / "output.csv"

        commands.concat(files, str(output), "vertical")

        df = read_table(output)
        assert df["x"].to_list() == [0, 1, 2]


class TestJoin:
    def test_join_inner(self, tmp_path):
        left = tmp_path / "left.csv"
        right = tmp_path / "right.csv"
        left.write_text("id,val\n1,x\n2,y\n")
        right.write_text("id,name\n1,alice\n3,bob\n")
        output = tmp_path / "output.csv"

        commands.join(str(left), str(right), str(output), "id", "id", "inner")

        df = read_table(output)
        assert len(df) == 1
        assert df["id"].to_list() == [1]
        assert df["val"].to_list() == ["x"]
        assert df["name"].to_list() == ["alice"]

    def test_join_left(self, tmp_path):
        left = tmp_path / "left.csv"
        right = tmp_path / "right.csv"
        left.write_text("id,val\n1,x\n2,y\n")
        right.write_text("id,name\n1,alice\n3,bob\n")
        output = tmp_path / "output.csv"

        commands.join(str(left), str(right), str(output), "id", "id", "left")

        df = read_table(output)
        assert len(df) == 2
        assert df["id"].to_list() == [1, 2]

    def test_join_different_key_names(self, tmp_path):
        left = tmp_path / "left.csv"
        right = tmp_path / "right.csv"
        left.write_text("left_id,val\n1,x\n2,y\n")
        right.write_text("right_id,name\n1,alice\n2,bob\n")
        output = tmp_path / "output.csv"

        commands.join(
            str(left), str(right), str(output), "left_id", "right_id", "inner"
        )

        df = read_table(output)
        assert len(df) == 2


class TestGroupby:
    def test_groupby_mean(self, tmp_path):
        csv_file = tmp_path / "data.csv"
        csv_file.write_text("group,value\na,10\na,20\nb,30\n")
        output = tmp_path / "output.csv"

        commands.groupby(str(csv_file), "group", str(output), ["value"], ["mean"])

        df = read_table(output)
        assert len(df) == 2
        # Sort by group to make assertion order-independent
        df = df.sort("group")
        assert df["value"].to_list() == [15.0, 30.0]

    def test_groupby_sum(self, tmp_path):
        csv_file = tmp_path / "data.csv"
        csv_file.write_text("group,value\na,10\na,20\nb,30\n")
        output = tmp_path / "output.csv"

        commands.groupby(str(csv_file), "group", str(output), ["value"], ["sum"])

        df = read_table(output)
        df = df.sort("group")
        assert df["value"].to_list() == [30, 30]

    def test_groupby_count(self, tmp_path):
        csv_file = tmp_path / "data.csv"
        csv_file.write_text("group,value\na,10\na,20\nb,30\n")
        output = tmp_path / "output.csv"

        commands.groupby(str(csv_file), "group", str(output), ["value"], ["count"])

        df = read_table(output)
        df = df.sort("group")
        assert df["value"].to_list() == [2, 1]

    def test_groupby_multiple_columns(self, tmp_path):
        csv_file = tmp_path / "data.csv"
        csv_file.write_text("group,x,y\na,10,100\na,20,200\nb,30,300\n")
        output = tmp_path / "output.csv"

        commands.groupby(
            str(csv_file), "group", str(output), ["x", "y"], ["sum", "mean"]
        )

        df = read_table(output)
        df = df.sort("group")
        assert df["x"].to_list() == [30, 30]
        assert df["y"].to_list() == [150.0, 300.0]

    def test_groupby_min_max(self, tmp_path):
        csv_file = tmp_path / "data.csv"
        csv_file.write_text("group,x,y\na,10,100\na,20,200\na,15,150\n")
        output = tmp_path / "output.csv"

        commands.groupby(
            str(csv_file), "group", str(output), ["x", "y"], ["min", "max"]
        )

        df = read_table(output)
        assert df["x"].to_list()[0] == 10  # min of x
        assert df["y"].to_list()[0] == 200  # max of y

    def test_groupby_first_last(self, tmp_path):
        csv_file = tmp_path / "data.csv"
        csv_file.write_text("group,x,y\na,first_x,first_y\na,middle_x,middle_y\na,last_x,last_y\n")
        output = tmp_path / "output.csv"

        commands.groupby(
            str(csv_file), "group", str(output), ["x", "y"], ["first", "last"]
        )

        df = read_table(output)
        assert df["x"].to_list()[0] == "first_x"
        assert df["y"].to_list()[0] == "last_y"

    def test_groupby_mismatched_columns_rules(self, tmp_path):
        csv_file = tmp_path / "data.csv"
        csv_file.write_text("group,value\na,10\n")
        output = tmp_path / "output.csv"

        with pytest.raises(ValueError, match="Number of columns must match"):
            commands.groupby(
                str(csv_file), "group", str(output), ["value"], ["mean", "sum"]
            )

    def test_groupby_invalid_rule(self, tmp_path):
        csv_file = tmp_path / "data.csv"
        csv_file.write_text("group,value\na,10\n")
        output = tmp_path / "output.csv"

        with pytest.raises(ValueError, match="Unknown aggregation"):
            commands.groupby(
                str(csv_file), "group", str(output), ["value"], ["invalid"]
            )
