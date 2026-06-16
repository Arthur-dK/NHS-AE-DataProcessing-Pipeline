import pandas as pd
import pytest
from main.pipeline import DataProcessingPipeline
from main.preprocessing import FixColumnTypes, DropMissingValues


class TestDataProcessingPipeline:
    def test_pipeline_run(self):
        def mock_data_loader():
            return pd.DataFrame({
                "Column1": ["1,000", "2,000", "3,000"],
                "Column2": ["Jan-24", "Feb-24", "Mar-24"],
            })

        data = mock_data_loader()
        preprocessing_steps = [
            FixColumnTypes({"Column1": "Int64"}),
            DropMissingValues(),
        ]

        pipeline = DataProcessingPipeline(
            data=data,
            preprocessing_steps=preprocessing_steps,
        )

        pipeline.run()
        processed_data = pipeline.get_processed_data()

        assert not processed_data.empty
        assert processed_data["Column1"].dtype == "Int64"

    def test_pipeline_no_run(self):
        pipeline = DataProcessingPipeline(
            data=pd.DataFrame(),
            preprocessing_steps=[],
        )

        with pytest.raises(ValueError, match="Pipeline has not been run yet"):
            pipeline.get_processed_data()

    def test_pipeline_with_preprocessing_steps(self):
        def mock_data_loader():
            return pd.DataFrame({
                "Column1": ["1,000", "2,000", None],
                "Column2": ["Jan-24", "Feb-24", "Mar-24"],
            })

        data = mock_data_loader()
        preprocessing_steps = [
            FixColumnTypes({"Column1": "Int64"}),
            DropMissingValues(),
        ]

        pipeline = DataProcessingPipeline(
            data=data,
            preprocessing_steps=preprocessing_steps,
        )

        pipeline.run()
        processed_data = pipeline.get_processed_data()

        assert processed_data["Column1"].isnull().sum() == 0
        assert processed_data["Column1"].dtype == "Int64"