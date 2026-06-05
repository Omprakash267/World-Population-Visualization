"""DataCleaner module for the World Population EDA Dashboard."""

import logging
import pandas as pd

from constants import COLUMN_RENAME_MAP, POPULATION_COLUMNS

logger = logging.getLogger(__name__)


class DataCleaner:
    """Loads, cleans, and exports the world population CSV dataset."""

    def __init__(self, filepath: str) -> None:
        self.filepath = filepath

    def load(self) -> pd.DataFrame:
        """Read the CSV into a DataFrame.

        Raises:
            FileNotFoundError: If the CSV file does not exist at self.filepath.
        """
        try:
            return pd.read_csv(self.filepath)
        except FileNotFoundError:
            raise FileNotFoundError(f"CSV file not found: {self.filepath}")

    def rename_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Rename columns using COLUMN_RENAME_MAP from constants."""
        return df.rename(columns=COLUMN_RENAME_MAP)

    def cast_dtypes(self, df: pd.DataFrame) -> pd.DataFrame:
        """Cast population columns to int64 and float columns to float64."""
        df = df.copy()
        for col in POPULATION_COLUMNS:
            if col in df.columns:
                df[col] = df[col].astype("int64")
        for col in ("growth_rate", "density_per_km2", "world_population_percentage"):
            if col in df.columns:
                df[col] = df[col].astype("float64")
        return df

    def deduplicate(self, df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicate cca3 rows, keeping the first occurrence."""
        before = len(df)
        df = df.drop_duplicates(subset="cca3", keep="first")
        removed = before - len(df)
        logger.info("deduplicate: removed %d duplicate cca3 row(s)", removed)
        return df

    def fill_missing(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fill NaNs in population columns with the column median."""
        df = df.copy()
        for col in POPULATION_COLUMNS:
            if col in df.columns:
                missing_count = df[col].isna().sum()
                if missing_count > 0:
                    median_val = df[col].median()
                    df[col] = df[col].fillna(median_val)
                    logger.info("fill_missing: filled %d NaN(s) in '%s' with median %.2f", missing_count, col, median_val)
        return df

    def flag_missing_categorical(self, df: pd.DataFrame) -> pd.DataFrame:
        """Exclude rows with missing country_territory, capital, or continent values."""
        categorical_cols = ["country_territory", "capital", "continent"]
        present_cols = [c for c in categorical_cols if c in df.columns]
        mask = df[present_cols].isna().any(axis=1)
        flagged_count = mask.sum()
        if flagged_count > 0:
            logger.warning(
                "flag_missing_categorical: excluding %d row(s) with missing values in %s",
                flagged_count,
                present_cols,
            )
        return df[~mask].reset_index(drop=True)

    def verify_rank_uniqueness(self, df: pd.DataFrame) -> None:
        """Assert that rank values are unique integers after deduplication.

        Logs a warning if ranks are not unique; raises AssertionError if
        the rank column is missing entirely.
        """
        if "rank" not in df.columns:
            raise AssertionError("Column 'rank' not found in DataFrame.")
        if not df["rank"].is_unique:
            duplicated = df["rank"][df["rank"].duplicated(keep=False)].tolist()
            logger.warning("Rank values are not unique. Duplicated ranks: %s", duplicated)

    def export(self, df: pd.DataFrame, out_path: str) -> None:
        """Write the cleaned DataFrame to CSV at out_path (no index)."""
        df.to_csv(out_path, index=False)
        logger.info("export: wrote cleaned CSV to '%s'", out_path)

    def run(self) -> pd.DataFrame:
        """Chain all cleaning steps and return the cleaned DataFrame.

        Also writes world_population_cleaned.csv via export().
        """
        df = self.load()
        df = self.rename_columns(df)
        df = self.fill_missing(df)
        df = self.cast_dtypes(df)
        df = self.deduplicate(df)
        df = self.flag_missing_categorical(df)
        self.verify_rank_uniqueness(df)
        self.export(df, "world_population_cleaned.csv")
        return df
