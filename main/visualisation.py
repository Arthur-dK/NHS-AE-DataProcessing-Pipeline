from typing import Sequence, Union

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


class AEVisualiser:
    """
    Responsible for converting analytical outputs into appropriate visualisations
    """

    def __init__(self) -> None:
        pass

    def plot_line_chart(
        self,
        x_data: Sequence,
        y_data: Union[Sequence, pd.Series, pd.DataFrame],
        title: str,
        xlabel: str,
        ylabel: str,
    ) -> None:
        """
        Plots a line chart.
        """
        plt.figure()
        plt.plot(x_data, y_data, marker="o")
        plt.title(title)
        plt.xlabel(xlabel)
        plt.ylabel(ylabel)
        plt.grid(True)
        plt.show()

    def plot_bar_chart(
        self,
        categories: Sequence,
        values: Union[Sequence, pd.Series, pd.DataFrame],
        title: str,
        xlabel: str,
        ylabel: str,
    ) -> None:
        """
        Plots a bar chart.
        """
        plt.figure()
        if hasattr(values, "ndim") and values.ndim == 2:
            y_positions = np.arange(len(categories))
            bar_height = 0.4
            first_label = (
                values.columns[0] if hasattr(values, "columns") else "Series 1"
            )
            second_label = (
                values.columns[1] if hasattr(values, "columns") else "Series 2"
            )
            plt.barh(
                y_positions - bar_height / 2,
                values.iloc[:, 0],
                height=bar_height,
                label=first_label,
                color="skyblue",
            )
            plt.barh(
                y_positions + bar_height / 2,
                values.iloc[:, 1],
                height=bar_height,
                label=second_label,
                color="salmon",
            )
            plt.yticks(y_positions, categories)
            plt.legend()
        else:
            plt.barh(categories, values, color="skyblue")
        plt.title(title)
        plt.xlabel(xlabel)
        plt.ylabel(ylabel)
        plt.grid(axis="y", linestyle="--", alpha=0.7)
        plt.show()

    def plot_national_attendance_trend(self, df: pd.DataFrame) -> None:
        """
        Visualizes monthly percentage of patients seen within 4 hours.
        """
        self.plot_line_chart(
            x_data=df["Month"],
            y_data=df[
                [
                    "Under 4 hours attendances per day",
                    "Under 4 hours per day 12 month rolling average",
                ]
            ],
            title="Monthly attendance trends",
            xlabel="Month",
            ylabel="Number of attendances less than 4 hours",
        )

    def plot_emergency_admissions_trend(self, df: pd.DataFrame) -> None:
        """
        Visualizes emergency admissions trend over time.
        """
        self.plot_line_chart(
            x_data=df["Year"],
            y_data=df["Emergency Admissions via A&E"],
            title="Emergency Admissions Trend",
            xlabel="Year",
            ylabel="Emergency Admissions",
        )

    def plot_provider_performance_snapshot(self, df: pd.DataFrame) -> None:
        """
        Visualizes total provider performance metrics.
        """
        self.plot_bar_chart(
            categories=df["Provider description"],
            values=df["Performance"],
            title="Provider Performance Snapshot",
            xlabel="Provider",
            ylabel="4 Hours or Less Performance",
        )

    def plot_order_by_4_hours_attendance(self, df: pd.DataFrame) -> None:
        """
        Visualizes providers ordered by attendances waiting 4 hours or less.
        """
        self.plot_bar_chart(
            categories=df["Provider name"],
            values=df["Percentage waiting 4 hours or less"],
            title="Providers by Attendances Waiting 4 Hours or Less",
            xlabel="Provider",
            ylabel="Percentage of Attendances Waiting 4 Hours or Less",
        )

    def plot_provider_time_comparison(self, df: pd.DataFrame) -> None:
        """
        Visualizes the providers with lowest metrics compared to all-time average.
        """
        self.plot_bar_chart(
            categories=df["Provider name"],
            values=df[
                [
                    "<4 Hours Difference (%)",
                    ">4 Hours Difference (%)",
                ]
            ],
            title=(
                "Providers by Percentage Difference in Attendances "
                "Compared to All-Time Average"
            ),
            xlabel="Provider",
            ylabel="Percentage Difference vs All-Time Average",
        )
