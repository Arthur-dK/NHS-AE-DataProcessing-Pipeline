import pandas as pd
import pytest
from main.loaders import CSVAELoader, AbstractDataLoader


class TestCSVAELoader:
    def test_remove_meta_valid_file(self, tmp_path):
        csv_content = (
            "meta1,meta2,meta3,,\n"
            "meta4,meta5,meta6,,\n"
            ",,,,\n"
            "Year,Month,Data1,Data2\n"
            "2020,Jan,100,200\n"
            "2021,Feb,150,250"
        )
        file_path = tmp_path / "test.csv"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(csv_content)

        loader = CSVAELoader(file_path=str(file_path))
        meta_rows = loader.remove_meta()

        assert meta_rows == 2, f"Expected 2 meta rows, got {meta_rows}"

    def test_load_csv_valid_file(self, tmp_path):
        csv_content = (
            "Year,Month,Data1,Data2\n"
            "2020,Jan,100,200\n"
            "2021,Feb,150,250"
        )
        file_path = tmp_path / "test.csv"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(csv_content)

        loader = CSVAELoader(file_path=str(file_path))
        data = loader.load()

        assert isinstance(data, pd.DataFrame), "Loaded data is not a DataFrame"
        assert not data.empty, "Loaded data is empty"
        assert list(data.columns) == [
            "Year",
            "Month",
            "Data1",
            "Data2",
        ], f"Unexpected columns: {data.columns}"

    def test_load_unsupported_file_format(self, tmp_path):
        file_path = tmp_path / "test.txt"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("Unsupported content")

        loader = CSVAELoader(file_path=str(file_path))

        with pytest.raises(ValueError, match="Unsupported file format"):
            loader.load()

    def test_load_missing_file(self):
        loader = CSVAELoader(file_path="non_existent_file.csv")

        with pytest.raises(ValueError, match="File not found"):
            loader.load()


class TestAbstractDataLoader:
    def test_abstract_data_loader_instantiation(self):
        with pytest.raises(TypeError, match="Can't instantiate abstract class"):
            AbstractDataLoader()
