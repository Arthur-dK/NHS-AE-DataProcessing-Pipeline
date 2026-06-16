import pandas as pd


class AEAnalysis:
    """
    Provides read-only analytical methods operating on the processed DataFrame.
    """

    def __init__(self, data: pd.DataFrame) -> None:
        self.data = data


    # Table 4
    def national_attendance_trend(self) -> pd.DataFrame:
        """
        Returns monthly attendance trends based on the data.
        """
        attendance_col = "Under 4 hours attendances per day"
        rolling_col = "Under 4 hours per day 12 month rolling average"
        if (
            attendance_col in self.data.columns
            and rolling_col in self.data.columns
        ):
            return self.data[["Month", attendance_col, rolling_col]]
        raise ValueError(
            "The DataFrame must contain a 'Under 4 hours attendances per day' "
            "and 'Under 4 hours per day 12 month rolling average' column."
        )

    # Table 10
    def emergency_admissions_trend(self) -> pd.DataFrame:
        """
        Returns emergency admissions trend over time.
        """
        admissions_col = "Emergency Admissions via A&E"
        if admissions_col in self.data.columns:
            return self.data[["Year", admissions_col]]
        raise ValueError(
            "The DataFrame must contain a 'Emergency Admissions via A&E' column."
        )

    # Table 13
    def provider_performance_snapshot(self) -> pd.DataFrame:
        """
        Returns total provider performance metrics.
        """
        if "Total Attendances" in self.data.columns:
            self.prov_data = self.data[1:9].copy()
            numerator = (
                "Number of attendances with a duration of less than or equal "
                "to 4 hrs in A&E"
            )
            self.prov_data["Performance"] = (
                self.prov_data[numerator] / self.prov_data["Total Attendances"]
            )
            return self.prov_data[
                ["Provider description", "Performance"]
            ].sort_values(by="Performance", ascending=False)
        raise ValueError(
            "The DataFrame must contain a 'Total Attendances' column."
            )

    # Tables 6 and 13
    def provider_time_comparison(self, new_data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates the percentage difference in performance metrics for each
        provider between this year and the average since 2013.
        """
        required_columns = [
            "Provider name",
            "A&E Attendances",
            "Attendances waiting 4 hours or less",
            "Attendances waiting  over 4 hours",
            "Percentage waiting 4 hours or less",
        ]

        new_data_columns = [
            "Provider description",
            "Code",
            "Total Attendances  MSitAE",
            "Number of attendances with a duration of less than or equal "
            "to 4 hrs in A&E MSitAE",
            "Number of attendances with a duration of more than 4 hrs in "
            "A&E MSitAE",
            "% of total attendances - 4 hrs or less in A&E MSitAE",
        ]

        if not all(col in self.data.columns for col in required_columns):
            raise ValueError(
                "The original DataFrame must contain all required columns."
            )

        if not all(col in new_data.columns for col in new_data_columns):
            raise ValueError(
                "The new DataFrame must contain all required columns."
            )

        new_data_renamed = new_data.rename(
            columns={"Provider description": "Provider name"}
        )
        merged_data = self.data.merge(new_data_renamed, on="Provider name")

        numeric_columns = [
            "Attendances waiting 4 hours or less",
            "Attendances waiting  over 4 hours",
            "Number of attendances with a duration of less than or equal "
            "to 4 hrs in A&E MSitAE",
            "Number of attendances with a duration of more than 4 hrs in "
            "A&E MSitAE",
        ]
        for column in numeric_columns:
            merged_data[column] = pd.to_numeric(
                merged_data[column], errors="coerce"
            )

        lt4_denominator = merged_data[
            "Attendances waiting 4 hours or less"
        ].replace(0, pd.NA)
        gt4_denominator = merged_data[
            "Attendances waiting  over 4 hours"
        ].replace(0, pd.NA)

        merged_data["<4 Hours Difference (%)"] = (
            (
                merged_data[
                    "Number of attendances with a duration of less than or equal "
                    "to 4 hrs in A&E MSitAE"
                ]
                - merged_data["Attendances waiting 4 hours or less"]
            )
            / lt4_denominator
            * 100
        )
        merged_data[">4 Hours Difference (%)"] = (
            (
                merged_data[
                    "Number of attendances with a duration of more than 4 hrs in "
                    "A&E MSitAE"
                ]
                - merged_data["Attendances waiting  over 4 hours"]
            )
            / gt4_denominator
            * 100
        )

        result = merged_data[
            [
                "Provider name",
                "<4 Hours Difference (%)",
                ">4 Hours Difference (%)",
            ]
        ].copy()

        result = result.dropna(
            subset=["<4 Hours Difference (%)", ">4 Hours Difference (%)"]
        )
        if result.empty:
            raise ValueError(
                "No provider rows have valid difference percentages. "
                "Check for empty or missing values in the dataset."
            )

        result["Combined Score"] = (
            result[">4 Hours Difference (%)"]
            - result["<4 Hours Difference (%)"]
        )
        result = result.sort_values(by="Combined Score", ascending=True)

        result_sort = result[0:9].copy()
        return result_sort[
            [
                "Provider name",
                "<4 Hours Difference (%)",
                ">4 Hours Difference (%)",
            ]
        ]

    def order_by_4_hours_attendance(self) -> pd.DataFrame:
        """
        Orders providers by the percentage of attendances waiting 4 hours or less in descending order.
        """
        column_name = "Percentage waiting 4 hours or less"
        if column_name in self.data.columns:
            self.data[column_name] = (
                self.data[column_name].str.rstrip("%").astype(float)
            )
            self.data = self.data.sort_values(
                by=column_name, ascending=False
            )
            self.prov_data = self.data[0:9].copy()
            return self.prov_data[["Provider name", column_name]]
        raise ValueError(
            "The DataFrame must contain a 'Percentage waiting 4 hours or less' "
            "column."
        )

    def getdata(self) -> pd.DataFrame:
        """
        Retrieve the processed DataFrame.
        """
        return self.data.copy()
