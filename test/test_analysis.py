import pandas as pd
import pytest
from main.analysis import AEAnalysis


class TestAEAnalysis:
    def test_national_attendance_trend(self):
        df = pd.DataFrame({
            "Month": ["Jan-24", "Feb-24", "Mar-24"],
            "Under 4 hours attendances per day": [100, 200, 300],
            "Under 4 hours per day 12 month rolling average": [90, 180, 250],
            "Meta": ["1", "2", "3"],
        })
        analysis = AEAnalysis(df)
        result = analysis.national_attendance_trend()

        assert not result.empty
        assert list(result.columns) == [
            "Month",
            "Under 4 hours attendances per day",
            "Under 4 hours per day 12 month rolling average",
        ]

    def test_emergency_admissions_trend(self):
        df = pd.DataFrame({
            "Year": [2020, 2021, 2022],
            "Emergency Admissions via A&E": [500, 600, 700],
            "Meta": ["1", "2", "3"],
        })
        analysis = AEAnalysis(df)
        result = analysis.emergency_admissions_trend()

        assert not result.empty
        assert list(result.columns) == ["Year", "Emergency Admissions via A&E"]

    def test_provider_performance_snapshot(self):
        df = pd.DataFrame({
            "Provider description": [
                f"Provider {letter}" for letter in "ABCDEFGHI"
            ],
            "Total Attendances": [
                1000,
                2000,
                1500,
                1200,
                1800,
                900,
                1100,
                1600,
                1400,
            ],
            "Number of attendances with a duration of less than or equal to 4 "
            "hrs in A&E": [
                800,
                1500,
                1100,
                900,
                1400,
                700,
                800,
                1200,
                1000,
            ],
        })
        analysis = AEAnalysis(df)
        result = analysis.provider_performance_snapshot()

        assert not result.empty
        assert list(result.columns) == ["Provider description", "Performance"]
        assert len(result) == 8
        assert result["Performance"].between(0, 1).all()

    def test_provider_time_comparison(self):
        original_data = pd.DataFrame({
            "Provider name": ["Provider A", "Provider B"],
            "A&E Attendances": [1000, 2000],
            "Attendances waiting 4 hours or less": [800, 1500],
            "Attendances waiting  over 4 hours": [200, 500],
            "Percentage waiting 4 hours or less": ["80%", "75%"],
        })

        new_data = pd.DataFrame({
            "Provider description": ["Provider A", "Provider B"],
            "Code": ["A", "B"],
            "Total Attendances  MSitAE": [1100, 2100],
            "Number of attendances with a duration of less than or equal to "
            "4 hrs in A&E MSitAE": [850, 1600],
            "Number of attendances with a duration of more than 4 hrs in "
            "A&E MSitAE": [250, 500],
            "% of total attendances - 4 hrs or less in A&E MSitAE": [
                "85%",
                "76%",
            ],
        })

        analysis = AEAnalysis(original_data)
        result = analysis.provider_time_comparison(new_data)

        assert not result.empty
        assert list(result.columns) == [
            "Provider name",
            "<4 Hours Difference (%)",
            ">4 Hours Difference (%)",
        ]
        provider_a = result[result["Provider name"] == "Provider A"].iloc[0]
        assert provider_a["<4 Hours Difference (%)"] == pytest.approx(6.25)
        assert provider_a[">4 Hours Difference (%)"] == pytest.approx(25.0)
