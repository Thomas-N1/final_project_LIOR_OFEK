# Data Directory

Place your retail dataset files here.

## Supported File Names

The pipeline will automatically detect files with these names:
- `online_retail.xlsx`
- `onlineretail.csv`
- `data.csv`
- `online_retail.csv`
- `Online Retail.xlsx`

## Required Dataset Format

Your dataset should contain these columns:
- **InvoiceNo**: Invoice number (transaction identifier)
- **StockCode**: Product code
- **Description**: Product description
- **Quantity**: Quantity purchased
- **InvoiceDate**: Date and time of purchase
- **UnitPrice**: Price per unit
- **CustomerID**: Customer identifier
- **Country**: Country where customer is located

## Dataset Source

The recommended dataset is the **Online Retail Dataset** available from:
- Kaggle: https://www.kaggle.com/datasets/vijayuv/onlineretail
- UCI ML Repository: https://archive.ics.uci.edu/ml/datasets/online+retail

## Notes

- Dataset should be in CSV or Excel format
- Minimum recommended size: 10,000+ rows
- The pipeline will handle data cleaning automatically
