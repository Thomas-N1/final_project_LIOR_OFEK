"""
Data Analyst Crew Tasks - defines tasks for data ingestion, cleaning, and EDA.
"""
from crewai import Task
from agents.data_analyst_agents import (
    create_data_ingestion_agent,
    create_data_cleaning_agent,
    create_eda_agent,
    create_data_contract_agent
)


def create_data_ingestion_task(agent) -> Task:
    """
    Create task for loading and validating raw data.

    Args:
        agent: The data ingestion agent

    Returns:
        Task: Configured data ingestion task
    """
    return Task(
        description="""Load the retail dataset from the data/ directory. The file may be named
        'online_retail.xlsx' or 'data.csv'. Perform the following steps:

        1. Check if the file exists in the data/ directory
        2. Load the dataset using appropriate tools
        3. Validate the data has the expected columns: InvoiceNo, StockCode, Description,
           Quantity, InvoiceDate, UnitPrice, CustomerID, Country
        4. Check for basic data quality issues (missing values, data types, etc.)
        5. Report on the dataset size, structure, and any immediate concerns

        Provide a detailed summary of what you found including row count, column count,
        data types, and initial quality assessment.""",
        expected_output="""A comprehensive report containing:
        - File location and name
        - Dataset dimensions (rows x columns)
        - List of all columns with their data types
        - Initial data quality assessment (missing values, duplicates)
        - Sample of the first few rows
        - Any immediate concerns or warnings
        - Confirmation that the dataset is ready for cleaning""",
        agent=agent
    )


def create_data_cleaning_task(agent, context) -> Task:
    """
    Create task for cleaning the dataset.

    Args:
        agent: The data cleaning agent
        context: Context from previous task (ingestion results)

    Returns:
        Task: Configured data cleaning task
    """
    return Task(
        description="""Clean the retail dataset based on the ingestion report. Apply the following
        data cleaning procedures:

        1. Handle Missing Values:
           - Remove rows where CustomerID is missing (can't predict without customer info)
           - Handle missing Descriptions appropriately
           - Check for missing values in other critical columns

        2. Remove Duplicates:
           - Identify and remove duplicate rows
           - Keep the first occurrence

        3. Fix Data Types:
           - Ensure InvoiceDate is datetime
           - Ensure numeric columns (Quantity, UnitPrice) are proper numeric types
           - Ensure CustomerID is string/integer as appropriate

        4. Handle Outliers:
           - Check for negative quantities (returns) - flag or handle appropriately
           - Check for unrealistic prices (too high or too low)
           - Identify any anomalous transactions

        5. Data Validation:
           - Ensure Quantity and UnitPrice are reasonable
           - Validate date ranges
           - Check for any data integrity issues

        Save the cleaned dataset to: outputs/clean_data/clean_data.csv

        Document all cleaning decisions and their impact on the dataset.""",
        expected_output="""A detailed cleaning report containing:
        - Number of rows removed (with reasons)
        - Missing value handling strategy and impact
        - Duplicate removal count
        - Data type fixes applied
        - Outlier treatment decisions
        - Before/after statistics comparison
        - Confirmation that clean_data.csv has been saved
        - Final dataset dimensions
        - Data quality score/assessment""",
        agent=agent,
        context=context
    )


def create_eda_task(agent, context) -> Task:
    """
    Create task for exploratory data analysis.

    Args:
        agent: The EDA agent
        context: Context from previous task (cleaning results)

    Returns:
        Task: Configured EDA task
    """
    return Task(
        description="""Perform comprehensive exploratory data analysis on the cleaned retail
        dataset. The clean data is located at: outputs/clean_data/clean_data.csv

        Your analysis should include:

        1. Temporal Analysis:
           - Sales trends over time (daily, weekly, monthly)
           - Seasonality patterns
           - Peak shopping periods

        2. Product Analysis:
           - Top 10 best-selling products by quantity and revenue
           - Product categories performance
           - Price distribution analysis

        3. Customer Analysis:
           - Top customers by purchase value
           - Customer purchase frequency distribution
           - Average basket size analysis

        4. Geographic Analysis:
           - Sales by country
           - Top performing regions
           - Geographic distribution of revenue

        5. Business Metrics:
           - Total revenue calculation
           - Average order value
           - Revenue per customer
           - Distribution of order sizes

        Create visualizations using the data and describe them in detail:
        - Line charts for trends
        - Bar charts for comparisons
        - Histograms for distributions
        - Heatmaps for patterns

        Save outputs to:
        - outputs/eda_report.html (detailed HTML report with visualizations)
        - outputs/insights.md (3-5 key business insights in markdown)

        Focus on finding patterns that could help predict customer churn.""",
        expected_output="""A comprehensive EDA package containing:

        1. Statistical Summary:
           - Descriptive statistics for all numeric variables
           - Distribution characteristics
           - Correlation insights

        2. Visualization Descriptions:
           - Detailed description of each visualization to be created
           - Key patterns and trends observed
           - Anomalies or interesting findings

        3. Business Insights (3-5 key insights):
           - Actionable insights about customer behavior
           - Revenue drivers and patterns
           - Potential churn indicators
           - Recommendations for the ML model

        4. Data Readiness Assessment:
           - Confirmation that data is ready for ML modeling
           - Features that might be useful for churn prediction
           - Any additional feature engineering suggestions

        Confirmation that eda_report.html and insights.md have been created.""",
        agent=agent,
        context=context
    )


def create_dataset_contract_task(agent, context) -> Task:
    """
    Create task for generating the dataset contract.

    Args:
        agent: The data contract agent
        context: Context from previous tasks

    Returns:
        Task: Configured dataset contract task
    """
    return Task(
        description="""Create a comprehensive dataset contract in JSON format for handoff to
        the Data Science team. The contract should document everything about the cleaned dataset
        located at: outputs/clean_data/clean_data.csv

        The contract must include:

        1. Schema Information:
           - Complete list of columns
           - Data type for each column
           - Dataset shape (rows, columns)

        2. Quality Metrics:
           - Total row count
           - Total column count
           - Missing values per column (should be 0 or minimal after cleaning)
           - Duplicate count (should be 0)
           - Memory usage

        3. Statistical Summary:
           - Min, max, mean, median for numeric columns
           - Date range for InvoiceDate
           - Number of unique customers
           - Number of unique products

        4. Metadata:
           - File path to clean data
           - Creation timestamp
           - Validation status

        Save the contract to: outputs/dataset_contract.json

        This contract will be used by the Data Science crew to validate they're working
        with the correct dataset.""",
        expected_output="""A detailed confirmation report stating:
        - All schema information has been documented
        - All quality metrics have been calculated and included
        - Statistical summaries have been added
        - Contract has been saved to outputs/dataset_contract.json
        - Contract validation status (should be PASSED)
        - Summary of key contract elements:
          * Number of columns documented
          * Quality score
          * Dataset size
          * File path reference

        The JSON contract must be valid and complete, ready for the Data Science team.""",
        agent=agent,
        context=context
    )
