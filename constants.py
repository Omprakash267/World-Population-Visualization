"""Shared constants for the World Population EDA Dashboard."""

POPULATION_COLUMNS = [
    "pop_1970",
    "pop_1980",
    "pop_1990",
    "pop_2000",
    "pop_2010",
    "pop_2015",
    "pop_2020",
    "pop_2022",
]

COLUMN_RENAME_MAP = {
    "Country/Territory": "country_territory",
    "CCA3": "cca3",
    "Capital": "capital",
    "Continent": "continent",
    "2022 Population": "pop_2022",
    "2020 Population": "pop_2020",
    "2015 Population": "pop_2015",
    "2010 Population": "pop_2010",
    "2000 Population": "pop_2000",
    "1990 Population": "pop_1990",
    "1980 Population": "pop_1980",
    "1970 Population": "pop_1970",
    "Area (km²)": "area_km2",
    "Density (per km²)": "density_per_km2",
    "Growth Rate": "growth_rate",
    "World Population Percentage": "world_population_percentage",
    "Rank": "rank",
}
