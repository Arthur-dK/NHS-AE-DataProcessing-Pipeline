from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union
import pandas as pd

ColumnType = Union[str, type]


class PreprocessingStep(ABC):
    """
    Represents a single, reusable preprocessing operation applied to a DataFrame.
    Subclasses must implement the `process` method.
    """
    @abstractmethod
    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Apply the preprocessing step to the given DataFrame.
        """
        pass



class FixColumnTypes(PreprocessingStep):
    """
    Fixes the data types of specified columns in the DataFrame.
    """
    def __init__(self, column_types: Dict[str, ColumnType]) -> None:
        self.column_types = column_types

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        for column, dtype in self.column_types.items():
            if column in df.columns:
                if dtype == "Int64" or dtype == "float":
                    df[column] = df[column].replace({",": ""}, regex=True)
                    df[column] = df[column].replace({"  -   ": ""}, regex=True)
                    df[column] = pd.to_numeric(
                        df[column]
                        .str.replace("*", "", regex=False)
                        .str.replace("  -   ", "0", regex=False),
                        errors="coerce",
                    ).astype(dtype)
                elif dtype == "string":
                    df[column] = df[column].astype("string")
                elif dtype == "datetime":
                    df[column] = pd.to_datetime(df[column], format="%b-%y")
        return df



class DropMissingValues(PreprocessingStep):
    """
    Example subclass that drops rows with missing values.
    """
    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.drop(columns=df.columns[df.columns.str.contains("^Unnamed:")])
        return df.dropna()



class NormalizeColumn(PreprocessingStep):
    """
    Example subclass that normalizes a specific column.
    """
    def __init__(self, columns: List[str]) -> None:
        self.columns = columns

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        for column in self.columns:
            if column in df.columns:
                df[column] = (
                    (df[column] - df[column].min())
                    / (df[column].max() - df[column].min())
                )
        return df



class RemoveDuplicatesStep(PreprocessingStep):
    """
    Removes duplicate records based on specified columns.
    """
    def __init__(self, subset: Optional[List[str]] = None) -> None:
        self.subset = subset

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        return df.drop_duplicates(subset=self.subset)



class HandleMissingValuesStep(PreprocessingStep):
    """
    Handles missing values in the DataFrame by filling them with a specified value or method.
    """
    def __init__(
        self,
        fill_value: Optional[Any] = None,
        method: Optional[str] = None,
    ) -> None:
        self.fill_value = fill_value
        self.method = method

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        if self.method:
            return df.fillna(method=self.method)
        return df.fillna(value=self.fill_value)



class FilterYearStep(PreprocessingStep):
    """
    Filters rows to ensure all dates in the specified column are within the
    provided year-to-year period.
    """

    def __init__(self, date_column: str, year: int | str) -> None:
        self.date_column = date_column
        self.year = year

    def _parse_year(self) -> int:
        if isinstance(self.year, int):
            return self.year
        if isinstance(self.year, str):
            if "-" in self.year:
                return int(self.year.split("-", maxsplit=1)[0])
            return int(self.year)
        raise ValueError("year must be an int or a year string")

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        start_year = self._parse_year()
        end_year = start_year + 1
        year_label = f"{start_year}-{str(end_year)[-2:]}"
        if self.date_column in df.columns:
            if (
                df[self.date_column].dtype == str
                or df[self.date_column].dtype == object
            ):
                return df[df[self.date_column] == year_label]
            start_date = pd.Timestamp(f"{start_year}-01-01")
            end_date = pd.Timestamp(f"{end_year}-12-31")
            df = df[
                (df[self.date_column] >= start_date)
                & (df[self.date_column] <= end_date)
            ]

        return df



class FilterProviderStep(PreprocessingStep):
    """
    Filters rows to match providers in the specified column.
    """

    def __init__(self, prov_column: str, providers: List[str]) -> None:
        self.prov_column = prov_column
        self.providers = providers

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        if self.prov_column in df.columns:
            return df[df[self.prov_column].isin(self.providers)]
        return df
