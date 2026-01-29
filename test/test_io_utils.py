"""Tests for io_utils module."""

import polars as pl
import pytest

from tab_util.io_utils import detect_separator, read_table, write_table


class TestDetectSeparator:
    def test_csv_extension(self):
        assert detect_separator("data.csv") == ","
        assert detect_separator("data.CSV") == ","

    def test_tsv_extension(self):
        assert detect_separator("data.tsv") == "\t"
        assert detect_separator("data.TSV") == "\t"

    def test_tab_extension(self):
        assert detect_separator("data.tab") == "\t"
        assert detect_separator("data.TAB") == "\t"

    def test_unknown_extension_defaults_to_comma(self):
        assert detect_separator("data.txt") == ","
        assert detect_separator("data.dat") == ","


class TestReadTable:
    def test_read_csv(self, tmp_path):
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("a,b,c\n1,2,3\n4,5,6\n")

        df = read_table(csv_file)

        assert df.shape == (2, 3)
        assert df.columns == ["a", "b", "c"]
        assert df["a"].to_list() == [1, 4]

    def test_read_tsv(self, tmp_path):
        tsv_file = tmp_path / "test.tsv"
        tsv_file.write_text("a\tb\tc\n1\t2\t3\n4\t5\t6\n")

        df = read_table(tsv_file)

        assert df.shape == (2, 3)
        assert df.columns == ["a", "b", "c"]
        assert df["a"].to_list() == [1, 4]


class TestWriteTable:
    def test_write_csv(self, tmp_path):
        df = pl.DataFrame({"a": [1, 4], "b": [2, 5], "c": [3, 6]})
        csv_file = tmp_path / "output.csv"

        write_table(df, csv_file)

        content = csv_file.read_text()
        assert "," in content
        assert "\t" not in content
        assert "a,b,c" in content

    def test_write_tsv(self, tmp_path):
        df = pl.DataFrame({"a": [1, 4], "b": [2, 5], "c": [3, 6]})
        tsv_file = tmp_path / "output.tsv"

        write_table(df, tsv_file)

        content = tsv_file.read_text()
        assert "\t" in content
        assert "a\tb\tc" in content

    def test_roundtrip(self, tmp_path):
        original = pl.DataFrame({"x": [10, 20], "y": ["a", "b"]})
        csv_file = tmp_path / "roundtrip.csv"

        write_table(original, csv_file)
        loaded = read_table(csv_file)

        assert loaded.shape == original.shape
        assert loaded.columns == original.columns
        assert loaded["x"].to_list() == original["x"].to_list()
        assert loaded["y"].to_list() == original["y"].to_list()
