"""DataAnalyzer: statistical analysis and reporting for the World Population EDA Dashboard."""

import io
import logging

import pandas as pd

from constants import POPULATION_COLUMNS

logger = logging.getLogger(__name__)


class DataAnalyzer:
    def __init__(self, df: pd.DataFrame):
        self.df = df

    def summary(self) -> dict:
        """Return a summary dict with head, describe, info, country count, continents, year range."""
        buf = io.StringIO()
        self.df.info(buf=buf)
        info_str = buf.getvalue()

        years = [int(col.split("_")[1]) for col in POPULATION_COLUMNS]

        return {
            "head": self.df.head(),
            "describe": self.df.describe(),
            "info": info_str,
            "total_countries": len(self.df),
            "unique_continents": sorted(self.df["continent"].dropna().unique().tolist()),
            "year_range": (min(years), max(years)),
        }

    def top_n_countries(self, n: int = 10) -> pd.DataFrame:
        """Return top N countries sorted by pop_2022 descending."""
        return self.df.sort_values("pop_2022", ascending=False).head(n)

    def global_population_by_year(self) -> pd.Series:
        """Sum population columns across all countries; return Series indexed by integer year."""
        totals = self.df[POPULATION_COLUMNS].sum()
        years = [int(col.split("_")[1]) for col in POPULATION_COLUMNS]
        return pd.Series(totals.values, index=years)

    def mean_population_by_continent_year(self) -> pd.DataFrame:
        """Groupby continent, compute mean per year; return DataFrame (continent x year)."""
        grouped = self.df.groupby("continent")[POPULATION_COLUMNS].mean()
        grouped.columns = [int(col.split("_")[1]) for col in POPULATION_COLUMNS]
        return grouped

    def continent_population_2022(self) -> pd.Series:
        """Groupby continent, sum pop_2022; return Series indexed by continent."""
        return self.df.groupby("continent")["pop_2022"].sum()

    def correlation_matrix(self) -> pd.DataFrame:
        """Compute Pearson correlation matrix for all numeric columns.

        Logs a warning for any pair with |r| > 0.9 (excluding self-correlation).
        Returns the full correlation DataFrame.
        """
        corr = self.df.select_dtypes(include="number").corr(method="pearson")
        cols = corr.columns.tolist()
        for i, col_a in enumerate(cols):
            for col_b in cols[i + 1 :]:
                r = corr.loc[col_a, col_b]
                if abs(r) > 0.9:
                    logger.warning(
                        "High correlation detected: |r(%s, %s)| = %.4f",
                        col_a,
                        col_b,
                        r,
                    )
        return corr

    def detect_outliers(self, columns: list[str]) -> pd.DataFrame:
        """Detect outliers using the IQR method for the given columns.

        Flags values below Q1 - 1.5*IQR or above Q3 + 1.5*IQR.
        Returns a DataFrame with columns: country_territory, column, value.
        """
        records = []
        for col in columns:
            series = self.df[col].dropna()
            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)
            iqr = q3 - q1
            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr
            mask = (self.df[col] < lower) | (self.df[col] > upper)
            for _, row in self.df[mask][["country_territory", col]].iterrows():
                records.append({
                    "country_territory": row["country_territory"],
                    "column": col,
                    "value": row[col],
                })
        return pd.DataFrame(records, columns=["country_territory", "column", "value"])

    def generate_report(self, out_path: str) -> None:
        """Write a markdown report to out_path with key findings."""
        import os

        os.makedirs(os.path.dirname(out_path) if os.path.dirname(out_path) else ".", exist_ok=True)

        # Dataset shape
        shape = self.df.shape

        # Top 5 countries
        top5 = self.top_n_countries(5)[["country_territory", "pop_2022"]]

        # Continent with highest average growth rate
        avg_growth = self.df.groupby("continent")["growth_rate"].mean()
        top_continent = avg_growth.idxmax()
        top_growth_val = avg_growth.max()

        # Highly correlated pairs (|r| > 0.9, excluding self-correlation)
        corr = self.correlation_matrix()
        cols = corr.columns.tolist()
        high_corr_pairs = []
        for i, col_a in enumerate(cols):
            for col_b in cols[i + 1:]:
                r = corr.loc[col_a, col_b]
                if abs(r) > 0.9:
                    high_corr_pairs.append((col_a, col_b, r))

        # Outlier counts per column
        outlier_cols = ["pop_2022", "area_km2", "density_per_km2", "growth_rate"]
        outliers_df = self.detect_outliers(outlier_cols)
        outlier_counts = outliers_df.groupby("column").size().reindex(outlier_cols, fill_value=0)

        # Build markdown
        lines = [
            "# World Population EDA — Report",
            "",
            "## Dataset Overview",
            "",
            f"- Rows: {shape[0]}",
            f"- Columns: {shape[1]}",
            "",
            "## Top 5 Most Populated Countries (2022)",
            "",
            "| Rank | Country | Population (2022) |",
            "|------|---------|-------------------|",
        ]
        for rank, (_, row) in enumerate(top5.iterrows(), start=1):
            lines.append(f"| {rank} | {row['country_territory']} | {int(row['pop_2022']):,} |")

        lines += [
            "",
            "## Continent with Highest Average Growth Rate",
            "",
            f"**{top_continent}** — average growth rate: {top_growth_val:.4f}",
            "",
            "## Highly Correlated Variable Pairs (|r| > 0.9)",
            "",
        ]
        if high_corr_pairs:
            lines += [
                "| Variable A | Variable B | Pearson r |",
                "|------------|------------|-----------|",
            ]
            for col_a, col_b, r in high_corr_pairs:
                lines.append(f"| {col_a} | {col_b} | {r:.4f} |")
        else:
            lines.append("No highly correlated pairs found.")

        lines += [
            "",
            "## Outlier Counts (IQR Method)",
            "",
            "| Column | Outlier Count |",
            "|--------|---------------|",
        ]
        for col in outlier_cols:
            lines.append(f"| {col} | {outlier_counts[col]} |")

        lines += [
            "",
            "## Dashboard",
            "",
            "![Dashboard](dashboard.png)",
        ]

        with open(out_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

        logger.info("Report written to %s", out_path)
