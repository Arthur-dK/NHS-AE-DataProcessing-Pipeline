import pandas as pd
from .preprocessing import PreprocessingStep


class PipelineConfig:
    """
    Functions that configure the data processing pipeline.
    """

    def __init__(self, preprocessing_steps=None):
        self.preprocessing_steps = preprocessing_steps or []

    def add_step(self, step: PreprocessingStep) -> None:
        """
        Add a preprocessing step to the pipeline.
        """
        self.preprocessing_steps.append(step)

    def remove_step(self, step: PreprocessingStep) -> None:
        """
        Remove a preprocessing step from the pipeline.
        """
        if step in self.preprocessing_steps:
            self.preprocessing_steps.remove(step)

    def apply(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Apply the configured preprocessing steps to the data.
        """
        for step in self.preprocessing_steps:
            data = step.process(data)
        return data