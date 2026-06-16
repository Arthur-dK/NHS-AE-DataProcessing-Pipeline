import csv
from abc import ABC, abstractmethod
from typing import Optional

import pandas as pd


class AbstractDataLoader(ABC):
    """
    Abstract base class for data loaders.
    Defines a common interface for all data loaders.
    """

    @abstractmethod
    def load(self) -> pd.DataFrame:
        """
        Load data and return it as a pandas DataFrame.
        This method must be implemented by all subclasses.
        """
        pass



class CSVAELoader(AbstractDataLoader):
    """
    A data loader for NHS A&E datasets from CSV or Excel files.
    Performs basic validation such as column presence and date parsing.
    """

    def __init__(
        self, file_path: str, sheet_name: Optional[str] = None
    ) -> None:
        self.file_path = file_path
        self.sheet_name = sheet_name


    def remove_meta(self) -> int:
        """
        Detect the header row in a CSV file by checking for the first row with
        non-numeric values.
        """
        try:
            last_empty_row = 0  # Default to 0 if no meta rows are found
            with open(self.file_path, "r", encoding="utf-8") as f:
                for i, line in enumerate(f):
                    if line.strip().endswith(","):
                        if not line.strip() or not line.replace(",", "").strip():
                            last_empty_row = i
                            if line.count(",,") > 2:
                                last_empty_row += 1

            return last_empty_row

        except FileNotFoundError as exc:
            raise ValueError(f"File not found: {self.file_path}") from exc
        except csv.Error as exc:
            raise ValueError(f"Failed to detect header row: {exc}") from exc


    def load(self) -> pd.DataFrame:
        """
        Load the dataset, validate required columns, and parse dates if specified.
        For Excel files, the first sheet is loaded by default.
        """
        try:
            if self.file_path.endswith(".csv"):
                meta = self.remove_meta()
                data = pd.read_csv(
                    self.file_path,
                    skiprows=meta,
                )
                is_numeric_header = all(
                    cell.strip().isdigit() or "-" in cell.strip()
                    for cell in data.columns[1:]
                )
                if is_numeric_header:
                    data = data.transpose()
                    data.columns = data.iloc[0]
                    data = data[1:].reset_index()
                    data.rename(columns={"index": "Year"}, inplace=True)

                data = data.rename(
                    columns=(
                        lambda x: x.replace(".1", " MSitAE")
                        if x.endswith(".1")
                        else x
                    )
                )

                for col in [col for col in data.columns if "Unnamed" in str(col)]:
                    data.rename(columns={col: "Month"}, inplace=True)
            elif self.file_path.endswith((".xls", ".xlsx")):
                data = pd.read_excel(self.file_path, sheet_name=self.sheet_name)
                if isinstance(data, dict):
                    first_key = next(iter(data))
                    data = data[first_key]
            else:
                raise ValueError(
                    "Unsupported file format. Only CSV and Excel files are "
                    "supported."
                )
        except Exception as exc:
            raise ValueError(f"Failed to load file: {exc}") from exc

        return data