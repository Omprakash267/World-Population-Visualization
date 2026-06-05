"""DashboardVisualizer: chart rendering and dashboard composition for the World Population EDA Dashboard."""

import logging
import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from analyzer import DataAnalyzer

logger = logging.getLogger(__name__)


class DashboardVisualizer:
    def __init__(self, df: pd.DataFrame, analyzer: DataAnalyzer):
        self.df = df
        self.analyzer = analyzer

    # ------------------------------------------------------------------
    # Univariate plots
    # ------------------------------------------------------------------

    def plot_population_histogram(self, ax) -> None:
        """Histogram of pop_2022 (blue, 30 bins) with axis labels and title."""
        ax.hist(self.df["pop_2022"].dropna(), bins=30, color="blue", edgecolor="white")
        ax.set_xlabel("Population (2022)")
        ax.set_ylabel("Count")
        ax.set_title("Distribution of 2022 Population")

    def plot_growth_rate_histogram(self, ax) -> None:
        """Histogram of growth_rate with KDE overlay (green) with axis labels and title."""
        data = self.df["growth_rate"].dropna()
        ax.hist(data, bins=30, color="green", edgecolor="white", density=True, alpha=0.6)
        sns.kdeplot(data, ax=ax, color="green", linewidth=2)
        ax.set_xlabel("Growth Rate")
        ax.set_ylabel("Density")
        ax.set_title("Distribution of Growth Rate")

    def plot_countries_per_continent(self, ax) -> None:
        """Bar chart of country count per continent sorted descending (blue) with axis labels and title."""
        counts = (
            self.df["continent"]
            .value_counts()
            .sort_values(ascending=False)
        )
        ax.bar(counts.index, counts.values, color="blue", edgecolor="white")
        ax.set_xlabel("Continent")
        ax.set_ylabel("Number of Countries")
        ax.set_title("Number of Countries per Continent")
        ax.tick_params(axis="x", rotation=45)

    # ------------------------------------------------------------------
    # Other chart stubs
    # ------------------------------------------------------------------

    def plot_top10_bar(self, ax) -> None:
        """Horizontal bar chart of top-10 countries by pop_2022 (blue), sorted descending."""
        top10 = self.analyzer.top_n_countries(10).sort_values("pop_2022", ascending=True)
        bars = ax.barh(top10["country_territory"], top10["pop_2022"], color="blue")
        for bar, val in zip(bars, top10["pop_2022"]):
            ax.text(
                bar.get_width(),
                bar.get_y() + bar.get_height() / 2,
                f"{int(val):,}",
                va="center",
                ha="left",
                fontsize=8,
            )
        ax.set_xlabel("Population (2022)")
        ax.set_ylabel("Country")
        ax.set_title("Top 10 Most Populated Countries (2022)")

    def plot_global_growth_line(self, ax) -> None:
        """Line chart of total global population over years 1970–2022 (blue, markers)."""
        series = self.analyzer.global_population_by_year()
        ax.plot(series.index, series.values, color="blue", marker="o", linewidth=2)
        ax.set_xlabel("Year")
        ax.set_ylabel("Population")
        ax.set_title("Global Population Growth (1970–2022)")

    def plot_continent_growth_lines(self, ax) -> None:
        """Multi-line chart of mean population by continent over years 1970–2022."""
        df_cont = self.analyzer.mean_population_by_continent_year()
        for continent, row in df_cont.iterrows():
            ax.plot(row.index, row.values, marker="o", linewidth=2, label=continent)
        ax.set_xlabel("Year")
        ax.set_ylabel("Population")
        ax.set_title("Mean Population by Continent (1970–2022)")
        ax.legend()

    def plot_continent_pie(self, ax) -> None:
        """Pie chart of continent pop_2022 shares with percentage + name labels; largest slice exploded."""
        data = self.analyzer.continent_population_2022().sort_values(ascending=False)
        explode = [0.05 if i == 0 else 0.0 for i in range(len(data))]
        ax.pie(
            data.values,
            labels=data.index,
            explode=explode,
            autopct="%1.1f%%",
            startangle=90,
        )
        ax.set_title("2022 World Population by Continent")

    def plot_scatter_pop_area(self, ax) -> None:
        """Scatter plot of pop_2022 (x) vs area_km2 (y), colored by continent, log scale on both axes."""
        continents = self.df["continent"].dropna().unique()
        for continent in sorted(continents):
            subset = self.df[self.df["continent"] == continent]
            ax.scatter(
                subset["pop_2022"],
                subset["area_km2"],
                label=continent,
                alpha=0.7,
                s=30,
            )
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("Population (2022)")
        ax.set_ylabel("Area (km²)")
        ax.set_title("Population vs Area by Continent (2022)")
        ax.legend(fontsize=7)

    def plot_scatter_growth_density(self, ax) -> None:
        """Scatter plot of growth_rate (x) vs density_per_km2 (y) in green."""
        data = self.df[["growth_rate", "density_per_km2"]].dropna()
        ax.scatter(data["growth_rate"], data["density_per_km2"], color="green", alpha=0.6, s=30)
        ax.set_xlabel("Growth Rate")
        ax.set_ylabel("Density (per km²)")
        ax.set_title("Growth Rate vs Population Density")

    def plot_correlation_heatmap(self, ax) -> None:
        """Seaborn heatmap of the Pearson correlation matrix with coolwarm palette."""
        corr = self.analyzer.correlation_matrix()
        sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
        ax.set_title("Correlation Matrix")
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha="right")
        ax.set_yticklabels(ax.get_yticklabels(), rotation=0)

    def plot_grouped_boxplot(self, ax) -> None:
        """Grouped box plot for years 2000/2010/2015/2020/2022 per continent."""
        year_cols = ["pop_2000", "pop_2010", "pop_2015", "pop_2020", "pop_2022"]
        year_labels = {
            "pop_2000": "2000",
            "pop_2010": "2010",
            "pop_2015": "2015",
            "pop_2020": "2020",
            "pop_2022": "2022",
        }
        melted = self.df[["continent"] + year_cols].melt(
            id_vars="continent",
            value_vars=year_cols,
            var_name="year",
            value_name="population",
        )
        melted["year"] = melted["year"].map(year_labels)
        sns.boxplot(data=melted, x="year", hue="continent", y="population", ax=ax)
        ax.set_xlabel("Year")
        ax.set_ylabel("Population")
        ax.set_title("Population Distribution by Continent and Year")
        ax.legend(title="Continent", fontsize=7, title_fontsize=8)

    def plot_pairplot(self) -> None:
        """Pairplot of pop_2022/area_km2/density_per_km2/growth_rate colored by continent."""
        cols = ["pop_2022", "area_km2", "density_per_km2", "growth_rate", "continent"]
        data = self.df[cols].dropna()
        if len(data) > 300:
            data = data.sample(300, random_state=42)
        os.makedirs("outputs", exist_ok=True)
        grid = sns.pairplot(data, vars=["pop_2022", "area_km2", "density_per_km2", "growth_rate"], hue="continent")
        grid.savefig("outputs/pairplot.png", dpi=150)
        plt.close(grid.fig)

    def plot_outlier_boxplots(self, axes) -> None:
        """Box plot for each of pop_2022, area_km2, density_per_km2, growth_rate with outliers in red."""
        columns = ["pop_2022", "area_km2", "density_per_km2", "growth_rate"]
        labels = {
            "pop_2022": "Population (2022)",
            "area_km2": "Area (km²)",
            "density_per_km2": "Density (per km²)",
            "growth_rate": "Growth Rate",
        }
        flierprops = dict(markerfacecolor="red", marker="o")
        for ax, col in zip(axes, columns):
            data = self.df[col].dropna()
            ax.boxplot(data, flierprops=flierprops)
            ax.set_title(labels[col])
            ax.set_ylabel(labels[col])

    def build_dashboard(self, out_path: str = "outputs/dashboard.png") -> None:
        """Compose a multi-panel dashboard using GridSpec(2, 3) and save at ≥150 DPI."""
        os.makedirs(os.path.dirname(out_path) if os.path.dirname(out_path) else "outputs", exist_ok=True)

        sns.set_style("whitegrid")

        fig = plt.figure(figsize=(18, 10))
        gs = plt.GridSpec(2, 3, figure=fig, hspace=0.45, wspace=0.35)

        # Row 0: top-10 bar spans cols 0-1, global growth line at col 2
        ax_top10 = fig.add_subplot(gs[0, 0:2])
        ax_growth = fig.add_subplot(gs[0, 2])

        # Row 1: continent pie at col 0, correlation heatmap at col 1, continent pie repeated at col 2
        ax_pie = fig.add_subplot(gs[1, 0])
        ax_heatmap = fig.add_subplot(gs[1, 1])
        ax_pie2 = fig.add_subplot(gs[1, 2])

        self.plot_top10_bar(ax_top10)
        self.plot_global_growth_line(ax_growth)
        self.plot_continent_pie(ax_pie)
        self.plot_correlation_heatmap(ax_heatmap)
        # Third panel in row 1: continent growth lines
        self.plot_continent_growth_lines(ax_pie2)

        fig.savefig(out_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        logger.info("Dashboard saved to %s", out_path)

    def render_plotly_charts(self, out_dir: str = "outputs") -> None:
        """Render optional interactive Plotly charts and save as HTML files.

        Skips gracefully with an info log if Plotly is not installed.
        """
        try:
            import plotly.express as px
        except ImportError:
            logger.info("Plotly is not installed; skipping interactive charts.")
            return

        os.makedirs(out_dir, exist_ok=True)

        # 7.1 — Interactive bar chart of top-10 countries by pop_2022
        top10 = self.analyzer.top_n_countries(10).sort_values("pop_2022", ascending=False)
        fig_bar = px.bar(
            top10,
            x="country_territory",
            y="pop_2022",
            title="Top 10 Most Populated Countries (2022)",
            labels={"country_territory": "Country", "pop_2022": "Population (2022)"},
        )
        bar_path = os.path.join(out_dir, "plotly_top10.html")
        fig_bar.write_html(bar_path)
        logger.info("Plotly top-10 bar chart saved to %s", bar_path)

        # 7.1 — Choropleth map of 2022 population using cca3
        fig_choropleth = px.choropleth(
            self.df,
            locations="cca3",
            color="pop_2022",
            hover_name="country_territory",
            title="World Population by Country (2022)",
            labels={"pop_2022": "Population (2022)"},
            color_continuous_scale=px.colors.sequential.Plasma,
        )
        choropleth_path = os.path.join(out_dir, "plotly_choropleth.html")
        fig_choropleth.write_html(choropleth_path)
        logger.info("Plotly choropleth map saved to %s", choropleth_path)

        # 7.2 — Interactive line chart of global population growth 1970–2022
        growth = self.analyzer.global_population_by_year().reset_index()
        growth.columns = ["year", "population"]
        fig_line = px.line(
            growth,
            x="year",
            y="population",
            title="Global Population Growth (1970–2022)",
            labels={"year": "Year", "population": "Population"},
            markers=True,
        )
        growth_path = os.path.join(out_dir, "plotly_growth.html")
        fig_line.write_html(growth_path)
        logger.info("Plotly global growth line chart saved to %s", growth_path)
