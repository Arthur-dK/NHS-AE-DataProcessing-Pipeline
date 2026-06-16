from typing import Iterable
import pandas as pd
from .preprocessing import PreprocessingStep


class DataProcessingPipeline:
    """
    Pipeline that applies preprocessing steps to loaded data.
    """

    def __init__(
        self,
        data: pd.DataFrame,
        preprocessing_steps: Iterable[PreprocessingStep],
    ) -> None:
        self.data = data
        self.preprocessing_steps = preprocessing_steps
        self.processed_data = None

    def run(self) -> None:
        """
        Apply all preprocessing steps.
        """
        data = self.data

        for step in self.preprocessing_steps:
            data = step.process(data)

        self.processed_data = data

    def get_processed_data(self) -> pd.DataFrame:
        """
        Returns the processed DataFrame.
        """
        if self.processed_data is None:
            raise ValueError("Pipeline has not been run yet.")
        return self.processed_data
