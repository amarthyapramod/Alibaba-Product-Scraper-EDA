# 🛒 Alibaba Product Scraper & Data Analysis

### 🚀 Overview
This project demonstrates a **web scraper** designed to extract relevant product data from **Alibaba's B2B marketplace**. The scraper collects information such as:
- Product titles, prices, ratings, sold quantities, and minimum order quantities (MOQ)
- Supplier details, including years in business

After collecting the data, the project performs **Exploratory Data Analysis (EDA)** to uncover insights, trends, and anomalies, with a focus on product pricing, sales patterns, and supplier performance. The project generates several visualizations and summaries of key insights.

---
The web scraper collects key product attributes from Alibaba's product listings, including:
- Product title
- Price
- Rating
- Minimum order quantity (MOQ)
- Sold quantity
- Supplier information

The data is then cleaned, analyzed, and visualized to derive insights about product trends, pricing, ratings, and more.

## Project Overview

This project provides a web scraping solution for extracting product data from Alibaba. It involves:

Scraping product information such as title, price, sales, rating, and supplier details.

Cleaning and preprocessing the scraped data.

Conducting Exploratory Data Analysis (EDA) to uncover insights and trends across multiple product categories.

The scraper uses Playwright to bypass CAPTCHA and requests for static content extraction. The collected data is analyzed to provide valuable insights, and outputs are visualized using matplotlib and seaborn.

## ⚙️ Technologies

- **Scraping**: `BeautifulSoup`, `Playwright`
- **Data Analysis**: `pandas`, `matplotlib`, `seaborn`
- **Web Scraping Approach**: The scraper uses **Playwright** for rendering JavaScript-heavy pages and handling CAPTCHA. 

> **Important Note**: Alibaba uses strict bot detection mechanisms, which may block automated scraping. To bypass this, the scraper uses **Playwright** for manual CAPTCHA solving. It's recommended to use **paid proxies** for consistent results and to avoid IP bans.

Project Overview

This project provides a web scraping solution for extracting product data from Alibaba. It involves:

Scraping product information such as title, price, sales, rating, and supplier details.

Cleaning and preprocessing the scraped data.

Conducting Exploratory Data Analysis (EDA) to uncover insights and trends across multiple product categories.

The scraper uses Playwright to bypass CAPTCHA and requests for static content extraction. The collected data is analyzed to provide valuable insights, and outputs are visualized using matplotlib and seaborn.

### 🧩 Features

- 🔍 **Data Scraping:**  
  Scrapes products from Alibaba based on categories like **industrial machinery**, **electronics**, **smartphones**, and **textiles**.

- 🧹 **Data Cleaning & Preprocessing:**  
  Cleans the scraped data to handle:
  - Price ranges (splitting into low and high prices)
  - Sold quantities
  - Ratings and reviews
  - Minimum order quantities (MOQ)

- 📊 **Exploratory Data Analysis (EDA):**  
  Analyzes the data to provide insights:
  - Price distributions and trends
  - Correlations between price, sales, ratings, and MOQ
  - Supplier and product performance analysis
  - Identifies outliers and anomalies

- 🔄 **Outlier Detection:**  
  Detects suspicious listings based on category-specific price thresholds and sales data, and removes them from the dataset.

- 📈 **Visualization:**  
  Generates insightful visualizations:
  - Price vs. Sold Quantity (scatter plots)
  - Price distribution (histograms, box plots)
  - Category-wise analysis (bar charts)
  - Correlation heatmaps

---

### 🧠 Architecture

- **Scraping:**  
  Built with **BeautifulSoup** and **Playwright** for handling static and dynamic content from Alibaba.

- **Data Cleaning:**  
  Uses **pandas** and **regex** for parsing and cleaning product attributes like price, rating, sold quantities, and MOQ.

- **Exploratory Data Analysis (EDA):**  
  Built with **matplotlib** and **seaborn** to generate various plots for price distributions, sales trends, and category analysis.

- **Outlier Detection:**  
  A category-based approach for identifying suspicious product listings (e.g., high prices and zero sales).

---

### 🧰 Installation

```bash
pip install -r requirements.txt
```

Note: You may need to install Playwright and the necessary browser binaries. Run the following to install Playwright:

```bash
python -m playwright install chromium
```

### ▶️ Usage

To start scraping, run the following script:
```bash
python alibaba_scraper_2.py
```
1. The script will ask for a search keyword (e.g., industrial machinery or electronics).

2. If alibaba bot detection system flags the user and loads captcha, manual captcha solving is required

3. It will scrape product listings from Alibaba and save them to a CSV file. Also saved raw_html files retrieved to debug the code if necessary

Then run the following script:
```bash
python eda_final.py
```
1. This script cleans and saved all the data scraped into a single file

2. Does EDA on the combined file and provides visual and descriptive insights from the data

3. The insights are saved for reference


## 📂 Files

alibaba_scraper_2.py: Main scraper script for fetching and parsing product data from Alibaba.

cleaner.py: Data cleaning and preprocessing functions.

eda_final.py: Script for performing exploratory data analysis (EDA) on the scraped data.

requirements.txt: List of required Python packages.

data/: Directory where the scraped data (.csv files) and raw HTML files are saved.

data/ raw_html: Contains raw HTML files from the Alibaba product pages scraped during the process.

data/ cleaned_data: Contains processed and cleaned data ready for analysis.

data/ visualization/: Contains generated plots and visualizations.



## 📦 Example Output

After running the scraper, the resulting data CSV will contain columns like:

Title	Price	Rating	Sold	Minimum Order	Supplier	Company	Link
Example Product	$10.99	4.5/5.0	100 sold	10 units	Supplier A	Company XYZ	Link

The script will also generate several visualizations and provide key insights on the dataset.

## 🧠 Insights

Here are some of the insights generated after the analysis:

High-Priced Products: Products with prices in the 99th percentile.

Popular but Low-Rated Products: Items with many reviews but a low rating (below 3.5/5).

Category Insights: Products with the best value, best ratings, and average prices per category.

Outlier Handling: Identification and removal of suspicious listings with extremely high prices but low or zero sales.

## 🛠️ Troubleshooting

If the script is getting blocked or encountering issues with CAPTCHAs:

Use paid proxies to mask your IP and avoid detection.

Consider using rotating proxies for continuous scraping.

## 🌱 Future Improvements

- Integrate automatic CAPTCHA solving using third-party services.

🧑‍💻 Author

Amarthya Pramod k
GitHub: @amarthyapramod