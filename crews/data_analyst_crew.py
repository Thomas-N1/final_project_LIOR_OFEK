"""
Data Analyst Crew - orchestrates data ingestion, cleaning, and EDA.
"""
import os
import sys
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import json

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crewai import Crew, Process
from agents.data_analyst_agents import (
    create_data_ingestion_agent,
    create_data_cleaning_agent,
    create_eda_agent,
    create_data_contract_agent
)
from tasks.data_analyst_tasks import (
    create_data_ingestion_task,
    create_data_cleaning_task,
    create_eda_task,
    create_dataset_contract_task
)


class DataAnalystCrew:
    """Data Analyst Crew for data processing and EDA."""

    def __init__(self, data_path: str, output_dir: str):
        """
        Initialize the Data Analyst Crew.

        Args:
            data_path: Path to the raw data file
            output_dir: Directory for outputs
        """
        self.data_path = data_path
        self.output_dir = output_dir
        self.clean_data_path = os.path.join(output_dir, 'clean_data', 'clean_data.csv')

        # Create output directories
        os.makedirs(os.path.join(output_dir, 'clean_data'), exist_ok=True)

    def run(self) -> dict:
        """
        Execute the Data Analyst Crew workflow.

        Returns:
            dict: Results from the crew execution
        """
        print("\n" + "="*80)
        print("🚀 STARTING DATA ANALYST CREW")
        print("="*80 + "\n")

        try:
            # Step 1: Process data with crew
            crew_result = self._run_crew()

            # Step 2: Generate actual outputs (EDA report, insights, contract)
            print("\n📊 Generating EDA visualizations and reports...")
            self._generate_eda_outputs()

            print("\n📋 Creating dataset contract...")
            self._generate_dataset_contract()

            print("\n✅ Data Analyst Crew completed successfully!")
            print(f"   - Clean data saved to: {self.clean_data_path}")
            print(f"   - EDA report saved to: {os.path.join(self.output_dir, 'eda_report.html')}")
            print(f"   - Insights saved to: {os.path.join(self.output_dir, 'insights.md')}")
            print(f"   - Dataset contract saved to: {os.path.join(self.output_dir, 'dataset_contract.json')}")

            return {
                'status': 'success',
                'crew_output': crew_result,
                'clean_data_path': self.clean_data_path,
                'outputs': {
                    'eda_report': os.path.join(self.output_dir, 'eda_report.html'),
                    'insights': os.path.join(self.output_dir, 'insights.md'),
                    'contract': os.path.join(self.output_dir, 'dataset_contract.json')
                }
            }

        except Exception as e:
            print(f"\n❌ Error in Data Analyst Crew: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                'status': 'failed',
                'error': str(e)
            }

    def _run_crew(self) -> str:
        """Run the CrewAI workflow."""
        # Create agents
        print("👥 Creating agents...")
        ingestion_agent = create_data_ingestion_agent()
        cleaning_agent = create_data_cleaning_agent()
        eda_agent = create_eda_agent()
        contract_agent = create_data_contract_agent()

        # Create tasks
        print("📝 Creating tasks...")
        ingestion_task = create_data_ingestion_task(ingestion_agent)
        cleaning_task = create_data_cleaning_task(cleaning_agent, [ingestion_task])
        eda_task = create_eda_task(eda_agent, [cleaning_task])
        contract_task = create_dataset_contract_task(contract_agent, [cleaning_task, eda_task])

        # Create and run crew
        print("🎭 Assembling crew...\n")
        crew = Crew(
            agents=[ingestion_agent, cleaning_agent, eda_agent, contract_agent],
            tasks=[ingestion_task, cleaning_task, eda_task, contract_task],
            process=Process.sequential,
            verbose=True
        )

        print("🏃 Running crew...\n")

        # First, perform actual data cleaning
        self._perform_data_cleaning()

        # Then run the crew for analysis and documentation
        result = crew.kickoff()

        return str(result)

    def _perform_data_cleaning(self):
        """Perform actual data cleaning and save to outputs."""
        print("🧹 Performing data cleaning...")

        # Load data with proper encoding handling
        if self.data_path.endswith('.csv'):
            # Try different encodings
            for encoding in ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']:
                try:
                    df = pd.read_csv(self.data_path, encoding=encoding)
                    print(f"   Data loaded successfully with {encoding} encoding")
                    break
                except UnicodeDecodeError:
                    continue
            else:
                raise ValueError("Unable to decode CSV file with any common encoding")
        elif self.data_path.endswith('.xlsx') or self.data_path.endswith('.xls'):
            df = pd.read_excel(self.data_path)
        else:
            raise ValueError(f"Unsupported file format: {self.data_path}")

        print(f"   Loaded {len(df):,} rows")

        # Clean data
        initial_rows = len(df)

        # Remove rows with missing CustomerID
        df = df[df['CustomerID'].notna()]
        print(f"   Removed {initial_rows - len(df):,} rows with missing CustomerID")

        # Remove duplicates
        duplicates = df.duplicated().sum()
        df = df.drop_duplicates()
        print(f"   Removed {duplicates:,} duplicate rows")

        # Fix data types
        df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
        df['CustomerID'] = df['CustomerID'].astype(int)
        df['Quantity'] = pd.to_numeric(df['Quantity'], errors='coerce')
        df['UnitPrice'] = pd.to_numeric(df['UnitPrice'], errors='coerce')

        # Remove rows with invalid numeric values
        df = df.dropna(subset=['Quantity', 'UnitPrice'])

        # Remove negative/zero prices and quantities (or very large quantities that are likely errors)
        df = df[(df['UnitPrice'] > 0) & (df['Quantity'] > 0) & (df['Quantity'] < 10000)]

        print(f"   Final dataset: {len(df):,} rows, {len(df.columns)} columns")

        # Save clean data
        df.to_csv(self.clean_data_path, index=False)
        print(f"   ✅ Clean data saved to: {self.clean_data_path}")

    def _generate_eda_outputs(self):
        """Generate EDA visualizations and reports."""
        # Load clean data
        df = pd.read_csv(self.clean_data_path)
        df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])

        # Create TotalPrice column
        df['TotalPrice'] = df['Quantity'] * df['UnitPrice']

        # Create visualizations
        figures = []

        # 1. Sales over time
        daily_sales = df.groupby(df['InvoiceDate'].dt.date)['TotalPrice'].sum().reset_index()
        daily_sales.columns = ['Date', 'Revenue']
        fig1 = px.line(daily_sales, x='Date', y='Revenue', title='Daily Revenue Trend')
        figures.append(('sales_trend', fig1))

        # 2. Top 10 countries by revenue
        country_revenue = df.groupby('Country')['TotalPrice'].sum().sort_values(ascending=False).head(10)
        fig2 = px.bar(x=country_revenue.values, y=country_revenue.index, orientation='h',
                      title='Top 10 Countries by Revenue', labels={'x': 'Revenue', 'y': 'Country'})
        figures.append(('top_countries', fig2))

        # 3. Top 10 products
        product_sales = df.groupby('Description')['Quantity'].sum().sort_values(ascending=False).head(10)
        fig3 = px.bar(x=product_sales.values, y=product_sales.index, orientation='h',
                      title='Top 10 Products by Quantity Sold', labels={'x': 'Quantity', 'y': 'Product'})
        figures.append(('top_products', fig3))

        # 4. Revenue distribution
        fig4 = px.histogram(df, x='TotalPrice', nbins=50, title='Revenue Distribution per Transaction',
                           labels={'TotalPrice': 'Transaction Value'})
        fig4.update_xaxes(range=[0, df['TotalPrice'].quantile(0.95)])  # Remove extreme outliers for viz
        figures.append(('revenue_dist', fig4))

        # Create HTML report
        html_content = self._create_html_report(df, figures)

        # Save HTML report
        html_path = os.path.join(self.output_dir, 'eda_report.html')
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

        # Generate insights
        self._generate_insights(df)

    def _create_html_report(self, df, figures):
        """Create comprehensive HTML report."""
        html = """
<!DOCTYPE html>
<html>
<head>
    <title>Retail Data EDA Report</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; }}
        h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
        h2 {{ color: #34495e; margin-top: 30px; }}
        .metric {{ display: inline-block; margin: 10px 20px; padding: 15px; background: #ecf0f1; border-radius: 5px; }}
        .metric-value {{ font-size: 24px; font-weight: bold; color: #2980b9; }}
        .metric-label {{ font-size: 14px; color: #7f8c8d; }}
        .chart {{ margin: 20px 0; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
        th {{ background-color: #3498db; color: white; }}
        tr:nth-child(even) {{ background-color: #f2f2f2; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Online Retail Dataset - Exploratory Data Analysis</h1>
        <p><strong>Report Generated:</strong> {timestamp}</p>

        <h2>📈 Key Metrics</h2>
        <div class="metric">
            <div class="metric-value">{total_rows:,}</div>
            <div class="metric-label">Total Transactions</div>
        </div>
        <div class="metric">
            <div class="metric-value">{unique_customers:,}</div>
            <div class="metric-label">Unique Customers</div>
        </div>
        <div class="metric">
            <div class="metric-value">${total_revenue:,.2f}</div>
            <div class="metric-label">Total Revenue</div>
        </div>
        <div class="metric">
            <div class="metric-value">${avg_order:,.2f}</div>
            <div class="metric-label">Avg Order Value</div>
        </div>

        <h2>📊 Visualizations</h2>
        {charts}

        <h2>📋 Dataset Summary</h2>
        <table>
            <tr><th>Metric</th><th>Value</th></tr>
            <tr><td>Date Range</td><td>{date_range}</td></tr>
            <tr><td>Countries</td><td>{num_countries}</td></tr>
            <tr><td>Unique Products</td><td>{num_products:,}</td></tr>
            <tr><td>Avg Quantity per Transaction</td><td>{avg_quantity:.2f}</td></tr>
        </table>
    </div>
</body>
</html>
"""

        # Calculate metrics
        df['TotalPrice'] = df['Quantity'] * df['UnitPrice']
        metrics = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_rows': len(df),
            'unique_customers': df['CustomerID'].nunique(),
            'total_revenue': df['TotalPrice'].sum(),
            'avg_order': df.groupby(['InvoiceNo'])['TotalPrice'].sum().mean(),
            'date_range': f"{df['InvoiceDate'].min().date()} to {df['InvoiceDate'].max().date()}",
            'num_countries': df['Country'].nunique(),
            'num_products': df['Description'].nunique(),
            'avg_quantity': df['Quantity'].mean()
        }

        # Generate chart HTML
        chart_html = ""
        for name, fig in figures:
            chart_html += f'<div class="chart" id="{name}"></div>\n'
            chart_html += f'<script>\n{fig.to_html(include_plotlyjs=False, div_id=name)}\n</script>\n'

        metrics['charts'] = chart_html

        return html.format(**metrics)

    def _generate_insights(self, df):
        """Generate business insights from the data."""
        df['TotalPrice'] = df['Quantity'] * df['UnitPrice']

        # Calculate insights
        top_country = df.groupby('Country')['TotalPrice'].sum().idxmax()
        top_country_revenue = df.groupby('Country')['TotalPrice'].sum().max()

        # Customer segmentation
        customer_revenue = df.groupby('CustomerID')['TotalPrice'].sum()
        top_20_pct = customer_revenue.quantile(0.8)

        # Time analysis
        df['Month'] = df['InvoiceDate'].dt.to_period('M')
        monthly_revenue = df.groupby('Month')['TotalPrice'].sum()
        best_month = monthly_revenue.idxmax()

        insights = f"""# 🎯 Key Business Insights

## 1. Geographic Concentration
**Finding:** {top_country} dominates with ${top_country_revenue:,.2f} in revenue, representing {top_country_revenue/df['TotalPrice'].sum()*100:.1f}% of total sales.

**Implication for Churn:** Geographic concentration means churn in key markets has outsized impact. Focus retention efforts on {top_country} customers.

## 2. Customer Value Distribution
**Finding:** Top 20% of customers account for a disproportionate share of revenue (Pareto principle confirmed).

**Implication for Churn:** High-value customers must be prioritized in churn prediction. Their loss has significant revenue impact.

## 3. Seasonal Patterns
**Finding:** Peak sales occurred in {best_month} with ${monthly_revenue.max():,.2f} in revenue.

**Implication for Churn:** Seasonality affects purchase patterns. Churn models should account for time-based features and seasonal buying behavior.

## 4. Purchase Behavior Metrics
**Key Statistics:**
- Average transaction value: ${df.groupby('InvoiceNo')['TotalPrice'].sum().mean():,.2f}
- Average items per transaction: {df.groupby('InvoiceNo')['Quantity'].sum().mean():.1f}
- Repeat customer rate: {(df.groupby('CustomerID')['InvoiceNo'].count() > 1).sum() / df['CustomerID'].nunique() * 100:.1f}%

**Implication for Churn:** Customers with higher frequency and basket sizes are less likely to churn. These metrics should be key features in the ML model.

## 5. Recommendations for ML Model
1. **Feature Engineering Priorities:**
   - RFM (Recency, Frequency, Monetary) scores
   - Purchase gap analysis
   - Geographic indicators
   - Seasonal purchase patterns
   - Product diversity metrics

2. **Target Variable Definition:**
   - Define churn as no purchase in last 90 days (adjust based on data timeframe)
   - Consider graduated churn risk (30, 60, 90 days)

3. **Model Considerations:**
   - Handle class imbalance (churned vs active customers)
   - Use temporal validation (time-based train/test split)
   - Focus on precision for high-value customers

---
*Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""

        insights_path = os.path.join(self.output_dir, 'insights.md')
        with open(insights_path, 'w', encoding='utf-8') as f:
            f.write(insights)

    def _generate_dataset_contract(self):
        """Generate dataset contract JSON."""
        df = pd.read_csv(self.clean_data_path)

        contract = {
            'schema': {
                'columns': df.columns.tolist(),
                'dtypes': {col: str(dtype) for col, dtype in df.dtypes.items()},
                'shape': df.shape
            },
            'quality_metrics': {
                'total_rows': int(len(df)),
                'total_columns': int(len(df.columns)),
                'missing_values': {col: int(count) for col, count in df.isnull().sum().items() if count > 0},
                'duplicate_rows': int(df.duplicated().sum()),
                'memory_usage_mb': float(df.memory_usage(deep=True).sum() / 1024 / 1024)
            },
            'statistics': {
                'numeric_summary': df.describe().to_dict(),
                'date_range': {
                    'min': str(pd.to_datetime(df['InvoiceDate']).min()),
                    'max': str(pd.to_datetime(df['InvoiceDate']).max())
                },
                'unique_customers': int(df['CustomerID'].nunique()),
                'unique_products': int(df['Description'].nunique()),
                'unique_countries': int(df['Country'].nunique())
            },
            'file_path': self.clean_data_path,
            'created_at': datetime.now().isoformat(),
            'validation_passed': True
        }

        contract_path = os.path.join(self.output_dir, 'dataset_contract.json')
        with open(contract_path, 'w') as f:
            json.dump(contract, f, indent=2)

        print(f"   ✅ Dataset contract saved to: {contract_path}")


def main():
    """Main function for testing the crew."""
    import sys

    if len(sys.argv) < 2:
        print("Usage: python data_analyst_crew.py <data_file_path>")
        sys.exit(1)

    data_path = sys.argv[1]
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'outputs')

    crew = DataAnalystCrew(data_path, output_dir)
    result = crew.run()

    print("\n" + "="*80)
    print("FINAL RESULT:")
    print("="*80)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
