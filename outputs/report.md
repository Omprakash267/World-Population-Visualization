# World Population EDA — Report

## Dataset Overview

- Rows: 234
- Columns: 17

## Top 5 Most Populated Countries (2022)

| Rank | Country | Population (2022) |
|------|---------|-------------------|
| 1 | China | 1,425,887,337 |
| 2 | India | 1,417,173,173 |
| 3 | United States | 338,289,857 |
| 4 | Indonesia | 275,501,339 |
| 5 | Pakistan | 235,824,862 |

## Continent with Highest Average Growth Rate

**Africa** — average growth rate: 1.0212

## Highly Correlated Variable Pairs (|r| > 0.9)

| Variable A | Variable B | Pearson r |
|------------|------------|-----------|
| pop_2022 | pop_2020 | 0.9999 |
| pop_2022 | pop_2015 | 0.9995 |
| pop_2022 | pop_2010 | 0.9986 |
| pop_2022 | pop_2000 | 0.9946 |
| pop_2022 | pop_1990 | 0.9872 |
| pop_2022 | pop_1980 | 0.9803 |
| pop_2022 | pop_1970 | 0.9732 |
| pop_2022 | world_population_percentage | 1.0000 |
| pop_2020 | pop_2015 | 0.9998 |
| pop_2020 | pop_2010 | 0.9991 |
| pop_2020 | pop_2000 | 0.9956 |
| pop_2020 | pop_1990 | 0.9887 |
| pop_2020 | pop_1980 | 0.9821 |
| pop_2020 | pop_1970 | 0.9753 |
| pop_2020 | world_population_percentage | 0.9999 |
| pop_2015 | pop_2010 | 0.9998 |
| pop_2015 | pop_2000 | 0.9973 |
| pop_2015 | pop_1990 | 0.9916 |
| pop_2015 | pop_1980 | 0.9857 |
| pop_2015 | pop_1970 | 0.9794 |
| pop_2015 | world_population_percentage | 0.9995 |
| pop_2010 | pop_2000 | 0.9986 |
| pop_2010 | pop_1990 | 0.9939 |
| pop_2010 | pop_1980 | 0.9888 |
| pop_2010 | pop_1970 | 0.9830 |
| pop_2010 | world_population_percentage | 0.9986 |
| pop_2000 | pop_1990 | 0.9983 |
| pop_2000 | pop_1980 | 0.9952 |
| pop_2000 | pop_1970 | 0.9910 |
| pop_2000 | world_population_percentage | 0.9946 |
| pop_1990 | pop_1980 | 0.9990 |
| pop_1990 | pop_1970 | 0.9966 |
| pop_1990 | world_population_percentage | 0.9872 |
| pop_1980 | pop_1970 | 0.9992 |
| pop_1980 | world_population_percentage | 0.9803 |
| pop_1970 | world_population_percentage | 0.9732 |

## Outlier Counts (IQR Method)

| Column | Outlier Count |
|--------|---------------|
| pop_2022 | 25 |
| area_km2 | 28 |
| density_per_km2 | 22 |
| growth_rate | 3 |

## Dashboard

![Dashboard](dashboard.png)
