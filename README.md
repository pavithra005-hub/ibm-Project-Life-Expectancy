# Life Expectancy – WHO (World Health Organization) – Data Analysis

## Project Information

- **Student:** P. Pavithra
- **Roll Number:** 26250167
- **Programme:** MCA
- **Year:** 1st Year
- **College:** St. Aloysius
- **Date:** 19 November 2026

## Project Overview

This project explores how health, education, economic and social factors are associated with life expectancy across countries. It uses the WHO Life Expectancy dataset, covering 193 countries from 2000 to 2015.

The dashboard presents the dataset, data-cleaning information, distribution analysis, global life-expectancy trends, comparisons between developed and developing countries, country rankings, correlations, and an interactive country data table.

## Problem Statement

Life expectancy differs across countries. Understanding how factors such as adult mortality, immunisation, schooling, income composition, GDP and disease burden relate to life expectancy can help explain global health inequalities and identify areas that deserve further attention.

## Objectives

1. Explore life expectancy patterns across countries and years.
2. Examine health, economic and social indicators in the dataset.
3. identify and handle missing values before analysis.
4. Compare life expectancy between developed and developing countries.
5. Study correlations between life expectancy and other numerical indicators.
6. Present the findings through an interactive visual dashboard.

## Dataset

- **Dataset name:** Life Expectancy (WHO)
- **Source:** Kaggle – https://www.kaggle.com/datasets/kumarajarshi/life-expectancy-who
- **Coverage:** 193 countries, 2000–2015
- **Size shown in the dashboard:** 2,938 records and 22 columns
- **Target variable:** Life Expectancy

The dataset contains indicators such as country, year, development status, adult mortality, infant deaths, alcohol consumption, immunisation rates, BMI, HIV/AIDS, GDP, population, schooling and income composition.

## Tools and Technologies

- **Python:** Data analysis
- **Pandas:** Data loading and data manipulation
- **NumPy:** Numerical operations
- **Matplotlib:** Data visualisation during analysis
- **HTML and CSS:** Dashboard structure and styling
- **JavaScript:** Dashboard interactions
- **Chart.js:** Interactive charts

## Data Preparation

The dashboard documents the following preparation steps:

- Checking for duplicate records.
- Checking invalid or negative values.
- Handling missing numerical values using median imputation.
- Checking immunisation percentage values against the valid 0–100 range.
- Reviewing zero values in the Schooling column rather than automatically removing them.

The dashboard reports 2,563 missing numerical cells filled during cleaning. Missing-value treatment can affect results, so columns with substantial missingness should be interpreted carefully.

## Dashboard Sections

1. **The Dataset:** Introduction, dataset source and structure.
2. **Data Cleaning:** Data-quality checks and missing-value treatment.
3. **Distribution Analysis:** Histograms, box plots, summary statistics and skewness.
4. **Big Picture:** Overall life-expectancy statistics.
5. **Trend Analysis:** Changes in average life expectancy from 2000 to 2015.
6. **Inequality Comparison:** Developed versus developing countries.
7. **Country Rankings:** Countries with higher and lower average life expectancy.
8. **Correlation Analysis:** Relationships between life expectancy and numerical indicators.
9. **Education Analysis:** Schooling compared with life expectancy.
10. **Explore the Data:** Searchable, filterable and sortable country data table.
11. **Key Takeaways:** Summary of the main observations.

## Main Observations Shown in the Dashboard

- The dashboard reports a global average life expectancy of approximately 69.2 years.
- It shows an increase in the global average from about 66.75 years in 2000 to 71.62 years in 2015.
- It reports an average of about 79.2 years for developed countries and 67.1 years for developing countries.
- Schooling has a reported positive correlation of approximately 0.752 with life expectancy.
- HIV/AIDS has a reported negative correlation of approximately -0.557 with life expectancy.

**Note:** Correlation describes association; it does not prove that one factor causes a change in life expectancy. Figures above are the values presented in this project's dashboard.

## How to Run the Project

1. Keep `report.html` in your project folder.
2. Double-click `report.html`, or right-click it and choose **Open with → Google Chrome**.
3. Wait for the dashboard to load.
4. Use the left navigation panel to move between sections.
5. Use the controls on the right to change chart views, rankings and filters.
6. Use the search and table controls to explore country records.

**Internet requirement:** The dashboard loads Chart.js from a CDN. An internet connection may be required for the charts to display correctly.

## Expected Outcome

The project provides an interactive overview of global life expectancy and its association with selected health, education, economic and social indicators. It helps users explore trends, compare country groups, identify differences between countries and understand relationships in the dataset.

## Limitations

- The dataset covers 2000–2015 and does not represent current life expectancy.
- Some columns contain missing values and imputation may influence statistical results.
- Correlation does not establish causation.
- The results depend on the quality and coverage of the source dataset.

## Future Enhancements

- Add more recent country-level health data.
- Add predictive modelling and evaluate model performance on unseen data.
- Include confidence intervals and statistical significance tests where appropriate.
- Improve the dashboard with additional country and year filters.

## Author

**P. Pavithra**  
MCA – 1st Year  
St. Aloysius
