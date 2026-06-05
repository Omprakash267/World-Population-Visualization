"""Entry point for the World Population EDA Dashboard pipeline."""

import logging
import sys

from cleaner import DataCleaner
from analyzer import DataAnalyzer
from visualizer import DashboardVisualizer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def main() -> None:
    """Wire all pipeline modules in sequence and produce output artifacts."""
    try:
        cleaner = DataCleaner("world_population.csv")
        df = cleaner.run()
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    analyzer = DataAnalyzer(df)
    analyzer.generate_report("outputs/report.md")

    viz = DashboardVisualizer(df, analyzer)
    viz.build_dashboard()
    viz.render_plotly_charts()


if __name__ == "__main__":
    main()
