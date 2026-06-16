from datetime import datetime

import pandas as pd

from main.preprocessing import (
    DropMissingValues,
    FilterYearStep,
    FixColumnTypes,
    HandleMissingValuesStep,
    NormalizeColumn,
    RemoveDuplicatesStep,
)


class TestPreprocessing:
    def test_fix_column_types(self):
        df = pd.DataFrame({
            "Column1": ["1,000", "2,000", "3,000"],
            "Column2": ["Jan-24", "Feb-24", "Mar-24"],
        })
        column_types = {
            "Column1": "Int64",
            "Column2": "datetime",
        }
        step = FixColumnTypes(column_types)
        processed_df = step.process(df)

        assert processed_df["Column1"].dtype == "Int64"
        assert pd.api.types.is_datetime64_any_dtype(processed_df["Column2"])

    def test_drop_missing_values(self):
        df = pd.DataFrame({
            "Column1": [1, 2, None],
            "Unnamed: 0": [None, None, None],
        })
        step = DropMissingValues()
        processed_df = step.process(df)

        assert processed_df.isnull().sum().sum() == 0
        assert "Unnamed: 0" not in processed_df.columns

    def test_normalize_column(self):
        df = pd.DataFrame({
            "Column1": [1, 2, 3],
        })
        step = NormalizeColumn(columns=["Column1"])
        processed_df = step.process(df)

        assert processed_df["Column1"].max() == 1
        assert processed_df["Column1"].min() == 0

    def test_remove_duplicates(self):
        df = pd.DataFrame({
            "Column1": [1, 1, 2],
            "Column2": ["A", "A", "B"],
        })
        step = RemoveDuplicatesStep(subset=["Column1"])
        processed_df = step.process(df)

        assert len(processed_df) == 2

    def test_handle_missing_values(self):
        df = pd.DataFrame({
            "Column1": [1, None, 3],
        })
        step = HandleMissingValuesStep(fill_value=0)
        processed_df = step.process(df)

        assert processed_df["Column1"].isnull().sum() == 0
        assert (processed_df["Column1"] == 0).sum() == 1

    def test_filter_year_step(self):
        df = pd.DataFrame({
            "Date": ["2024-01-01", "2023-12-31", "2025-06-15"],
        })
        df["Date"] = pd.to_datetime(df["Date"])
        step = FilterYearStep(date_column="Date", year=2024)
        processed_df = step.process(df)

        assert len(processed_df) == 2
        assert processed_df["Date"].min() >= pd.Timestamp("2024-01-01")
        assert processed_df["Date"].max() <= pd.Timestamp("2025-12-31")