
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import re
import glob
import os
from datetime import datetime
from cleaner import df_Cleaner

numeric_cols = ['price_low', 'price_high', 'sold_qty', 'min_order_num', 'rating_value', 'num_reviews']


def correlation_analysis(df, numeric_cols=numeric_cols):
    print("CORRELATION ANALYSIS")

    corr_data = df[numeric_cols].dropna()

    correlation = corr_data.corr()
        
    # Create heatmap
    plt.figure(figsize=(10, 8))
    sns.heatmap(correlation, annot=True, fmt='.2f', cmap='coolwarm', 
                   center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8})
    plt.title('Correlation Matrix of Product Attributes', fontsize=14, pad=20)
    plt.tight_layout()
    plt.show()
    plt.savefig('data/visualization/correlation_matrix.png', dpi=300, bbox_inches='tight')
    plt.close()
        
    # Print interesting correlations
    print("\n Notable Correlations:")
        
    # Get correlation pairs (excluding diagonal)
    corr_pairs = []
    for i in range(len(correlation.columns)):
        for j in range(i+1, len(correlation.columns)):
            corr_pairs.append({
                    'var1': correlation.columns[i],
                    'var2': correlation.columns[j],
                    'corr': correlation.iloc[i, j]
                })
        
    # Sort by absolute correlation
    corr_pairs_df = pd.DataFrame(corr_pairs)
    corr_pairs_df['abs_corr'] = corr_pairs_df['corr'].abs()
    top_corr = corr_pairs_df.nlargest(5, 'abs_corr')
        
    for _, row in top_corr.iterrows():
        direction = "positive" if row['corr'] > 0 else "negative"
        if row["corr"]>0.5 or row["corr"]<-0.5:
            print(f"  {row['var1']:15s} vs {row['var2']:15s}: {row['corr']:+.3f} ({direction})")
        
    print("\n Saved: correlation_matrix.png")
    print("="*60 + "\n")

# Histograms for numeric columns
def distribution_analysis(df,numeric_cols_list,category="", save_path="data/visualization/distribution_analysis"):
    if category:
        plot_title_suffix = f" (Category: {category})"
        df=df[df["category"]==category]
    else:
        plot_title_suffix = ""
    os.makedirs(save_path, exist_ok=True)
    print(f"Saving individual plots to: {os.path.abspath(save_path)}")
    fig, axes = plt.subplots(3, 2, figsize=(15, 18))
    axes = axes.flatten()
    for i, (col, ax) in enumerate(zip(numeric_cols_list, axes)):
        #print(i,col,ax)
        # Plot the histogram on the current axis 'ax'
        sns.histplot(df[col].dropna(), kde=True, bins=30, ax=ax)
        # Set titles and labels for the current subplot
        ax.set_title(f'Distribution of {col}{plot_title_suffix}', fontsize=14)
        ax.set_xlabel(col, fontsize=12)
        ax.set_ylabel('Count', fontsize=12)
    file_name = f"{category}_{col}_distribution.png"
    full_path = os.path.join(save_path, file_name)
    fig.suptitle(f"Numeric Column Distributions{plot_title_suffix}", fontsize=20, y=1.02)
    plt.tight_layout(pad=3.0, rect=[0, 0, 1, 0.98]) 
    plt.savefig(full_path, dpi=300, bbox_inches='tight') 
    print(f"Successfully saved combined plot to: {os.path.abspath(full_path)}")
    plt.show()
    plt.close()
    print("="*60 + "\n")


def price_analysis(df, category="", save_path="data/visualization/price_analysis"):

    # Filter by category if specified
    if category:
        plot_title_suffix = f" - {category.title()}"
        df_filtered = df[df["category"] == category].copy()
        file_prefix = f"{category}_"
    else:
        plot_title_suffix = " - All Categories"
        df_filtered = df.copy()
        file_prefix = "all_"
    
    # Create output directory
    os.makedirs(save_path, exist_ok=True)
    

    print(f"PRICE ANALYSIS{plot_title_suffix}")

    print(f"Analyzing {len(df_filtered)} products...")
    
    # Create figure with 4 subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Price Distribution Histogram
    price_data = df_filtered['price_low'].dropna()
    
    if len(price_data) > 0:
        axes[0, 0].hist(price_data, bins=50, color='steelblue', 
                       edgecolor='black', alpha=0.7)
        axes[0, 0].set_xlabel('Price (USD)', fontsize=11)
        axes[0, 0].set_ylabel('Frequency', fontsize=11)
        axes[0, 0].set_title(f'Price Distribution{plot_title_suffix}', fontsize=12, fontweight='bold')
        axes[0, 0].grid(axis='y', alpha=0.3)
        
        # Add statistics annotation
        mean_price = price_data.mean()
        median_price = price_data.median()
        axes[0, 0].axvline(mean_price, color='red', linestyle='--', 
                          linewidth=2, label=f'Mean: ${mean_price:.2f}')
        axes[0, 0].axvline(median_price, color='green', linestyle='--', 
                          linewidth=2, label=f'Median: ${median_price:.2f}')
        axes[0, 0].legend(fontsize=9)
    else:
        axes[0, 0].text(0.5, 0.5, 'No price data available', 
                       transform=axes[0, 0].transAxes, 
                       ha='center', va='center', fontsize=14, color='gray')
    
    
    # 2. Price by Category (Box Plot)
    
    if category:
        # For single category, show distribution differently
        if len(price_data) > 0:
            axes[0, 1].boxplot([price_data], labels=[category.title()])
            axes[0, 1].set_ylabel('Price (USD)', fontsize=11)
            axes[0, 1].set_title(f'Price Range{plot_title_suffix}', fontsize=12, fontweight='bold')
            axes[0, 1].grid(axis='y', alpha=0.3)
            
            # Add outlier count
            Q1 = price_data.quantile(0.25)
            Q3 = price_data.quantile(0.75)
            IQR = Q3 - Q1
            outliers = price_data[(price_data < Q1 - 1.5*IQR) | (price_data > Q3 + 1.5*IQR)]
            axes[0, 1].text(0.5, 0.95, f'Outliers: {len(outliers)}', 
                          transform=axes[0, 1].transAxes,
                          ha='center', va='top', fontsize=9,
                          bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        else:
            axes[0, 1].text(0.5, 0.5, 'No data', 
                          transform=axes[0, 1].transAxes,
                          ha='center', va='center', fontsize=14, color='gray')
    else:
        # For all categories, show comparison
        df_filtered.boxplot(column='price_low', by='category', ax=axes[0, 1])
        axes[0, 1].set_xlabel('Category', fontsize=11)
        axes[0, 1].set_ylabel('Price (USD)', fontsize=11)
        axes[0, 1].set_title('Price Distribution by Category', fontsize=12, fontweight='bold')
        axes[0, 1].get_figure().suptitle('')  # Remove default title
        plt.sca(axes[0, 1])
        plt.xticks(rotation=45, ha='right', fontsize=10)
        axes[0, 1].grid(axis='y', alpha=0.3)
    
    
    # 3. Price vs Rating Scatter
    
    valid_data = df_filtered[(df_filtered['price_low'].notna()) & 
                             (df_filtered['rating_value'].notna())]
    
    if len(valid_data) > 5:
        # Color points by category if viewing all
        if not category:
            categories = valid_data['category'].unique()
            colors = plt.cm.Set3(np.linspace(0, 1, len(categories)))
            
            for i, cat in enumerate(categories):
                cat_data = valid_data[valid_data['category'] == cat]
                axes[1, 0].scatter(cat_data['price_low'], cat_data['rating_value'],
                                 alpha=0.6, s=40, label=cat, 
                                 color=colors[i], edgecolors='black', linewidth=0.5)
            axes[1, 0].legend(fontsize=8, loc='best')
        else:
            axes[1, 0].scatter(valid_data['price_low'], valid_data['rating_value'],
                             alpha=0.6, s=40, c='green', 
                             edgecolors='black', linewidth=0.5)
        
        axes[1, 0].set_xlabel('Price (USD)', fontsize=11)
        axes[1, 0].set_ylabel('Rating (out of 5)', fontsize=11)
        axes[1, 0].set_title(f'Price vs Rating{plot_title_suffix}', fontsize=12, fontweight='bold')
        axes[1, 0].set_ylim(0, 5.5)
        axes[1, 0].grid(True, alpha=0.3)
        
        # Add correlation coefficient
        corr = valid_data['price_low'].corr(valid_data['rating_value'])
        axes[1, 0].text(0.05, 0.95, f'Correlation: {corr:+.3f}',
                       transform=axes[1, 0].transAxes,
                       ha='left', va='top', fontsize=9,
                       bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    else:
        axes[1, 0].text(0.5, 0.5, 'Insufficient data\n(need rating & price)',
                       transform=axes[1, 0].transAxes,
                       ha='center', va='center', fontsize=12, color='gray')
        axes[1, 0].set_title(f'Price vs Rating{plot_title_suffix}', fontsize=12, fontweight='bold')
    
    
    # 4. MOQ vs Price Scatter
    
    valid_data2 = df_filtered[(df_filtered['price_low'].notna()) & 
                              (df_filtered['min_order_num'].notna())]
    
    if len(valid_data2) > 5:
        # Color points by category if viewing all
        if not category:
            categories = valid_data2['category'].unique()
            colors = plt.cm.Set3(np.linspace(0, 1, len(categories)))
            
            for i, cat in enumerate(categories):
                cat_data = valid_data2[valid_data2['category'] == cat]
                axes[1, 1].scatter(cat_data['min_order_num'], cat_data['price_low'],
                                 alpha=0.6, s=40, label=cat,
                                 color=colors[i], edgecolors='black', linewidth=0.5)
            axes[1, 1].legend(fontsize=8, loc='best')
        else:
            axes[1, 1].scatter(valid_data2['min_order_num'], valid_data2['price_low'],
                             alpha=0.6, s=40, c='orange',
                             edgecolors='black', linewidth=0.5)
        
        axes[1, 1].set_xlabel('Minimum Order Quantity', fontsize=11)
        axes[1, 1].set_ylabel('Price (USD)', fontsize=11)
        axes[1, 1].set_title(f'MOQ vs Price{plot_title_suffix}', fontsize=12, fontweight='bold')
        axes[1, 1].grid(True, alpha=0.3)
        
        # Add correlation coefficient
        corr = valid_data2['min_order_num'].corr(valid_data2['price_low'])
        axes[1, 1].text(0.05, 0.95, f'Correlation: {corr:+.3f}',
                       transform=axes[1, 1].transAxes,
                       ha='left', va='top', fontsize=9,
                       bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    else:
        axes[1, 1].text(0.5, 0.5, 'Insufficient data\n(need MOQ & price)',
                       transform=axes[1, 1].transAxes,
                       ha='center', va='center', fontsize=12, color='gray')
        axes[1, 1].set_title(f'MOQ vs Price{plot_title_suffix}', fontsize=12, fontweight='bold')
    
    
    # Save and Display
    
    plt.tight_layout()
    
    # Save to file
    file_name = f"{file_prefix}price_analysis.png"
    full_path = os.path.join(save_path, file_name)
    plt.savefig(full_path, dpi=300, bbox_inches='tight')
    print(f"Successfully saved to: {os.path.abspath(full_path)}")
    
    plt.show()
    plt.close()
    
    
    # Print Statistics
    
    print(f"\nPrice Statistics{plot_title_suffix}:")
    
    if category:
        # Single category stats
        cat_prices = df_filtered['price_low'].dropna()
        if len(cat_prices) > 0:
            print(f"  Products analyzed: {len(cat_prices)}")
            print(f"  Price range: ${cat_prices.min():.2f} - ${cat_prices.max():.2f}")
            print(f"  Mean: ${cat_prices.mean():.2f}")
            print(f"  Median: ${cat_prices.median():.2f}")
            print(f"  Std Dev: ${cat_prices.std():.2f}")
    else:
        # Multi-category stats
        print(f"\n  {'Category':<25s} {'Min':>10s} {'Max':>10s} {'Mean':>10s} {'Median':>10s}")
        print(f"  {'-'*68}")
        
        for cat in sorted(df['category'].unique()):
            cat_prices = df[df['category'] == cat]['price_low'].dropna()
            if len(cat_prices) > 0:
                print(f"  {cat:<25s} ${cat_prices.min():>9,.2f} ${cat_prices.max():>9,.2f} "
                      f"${cat_prices.mean():>9,.2f} ${cat_prices.median():>9,.2f}")
    
    print(f"{'='*60}\n")


def plot_price_sold(df, categories, file_path="data/visualization/price_vs_sold"):
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes = axes.flatten()
    plot_title_suffix="Price Range Distribution"
    for i,ax in zip(categories,axes):
        df1=df[df["category"]==i].dropna()
        #print(len(df),df.columns)
        sns.scatterplot(data=df1, x='price_low', y='sold_qty',ax=ax)
        ax.set_title(i)
    fig.suptitle(f"Price vs Sold qty", fontsize=20, y=1.02)
    plt.tight_layout(pad=3.0, rect=[0, 0, 1, 0.98])   
    plt.savefig(file_path, dpi=300, bbox_inches='tight')   
    print(f"Successfully saved : {file_path}")
    plt.show()
    plt.close()
    print("="*60 + "\n")


def category_analysis(df):
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Product count by category
    category_counts = df['category'].value_counts()
    axes[0, 0].bar(range(len(category_counts)), category_counts.values, color='skyblue')
    axes[0, 0].set_xticks(range(len(category_counts)))
    axes[0, 0].set_xticklabels(category_counts.index, rotation=45, ha='right')
    axes[0, 0].set_ylabel('Number of Products')
    axes[0, 0].set_title('Product Count by Category')
    axes[0, 0].grid(axis='y', alpha=0.3)
    
    # 2. Average price by category
    category_price = df.groupby('category')['price_low'].mean().sort_values()
    axes[0, 1].barh(range(len(category_price)), category_price.values, color='lightcoral')
    axes[0, 1].set_yticks(range(len(category_price)))
    axes[0, 1].set_yticklabels(category_price.index)
    axes[0, 1].set_xlabel('Average Price (USD)')
    axes[0, 1].set_title('Average Price by Category')
    axes[0, 1].grid(axis='x', alpha=0.3)
    
    # 3. Average rating by category
    category_rating = df.groupby('category')['rating_value'].mean().sort_values()
    axes[1, 0].barh(range(len(category_rating)), category_rating.values, color='lightgreen')
    axes[1, 0].set_yticks(range(len(category_rating)))
    axes[1, 0].set_yticklabels(category_rating.index)
    axes[1, 0].set_xlabel('Average Rating (out of 5)')
    axes[1, 0].set_title('Average Rating by Category')
    axes[1, 0].set_xlim(0, 5)
    axes[1, 0].grid(axis='x', alpha=0.3)
    
    # 4. Average MOQ by category
    category_moq = df.groupby('category')['min_order_num'].mean().sort_values()
    axes[1, 1].barh(range(len(category_moq)), category_moq.values, color='plum')
    axes[1, 1].set_yticks(range(len(category_moq)))
    axes[1, 1].set_yticklabels(category_moq.index)
    axes[1, 1].set_xlabel('Average MOQ (units)')
    axes[1, 1].set_title('Average Minimum Order Quantity by Category')
    axes[1, 1].grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    plt.savefig('data/visualization/category_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Print insights
    print(f"\n Category Insights:")
    print(f"  Highest priced category: {category_price.idxmax()} (${category_price.max():.2f})")
    print(f"  Lowest priced category:  {category_price.idxmin()} (${category_price.min():.2f})")
    print(f"  Highest rated category:  {category_rating.idxmax()} ({category_rating.max():.2f}/5)")
    print(f"  Highest MOQ category:    {category_moq.idxmax()} ({category_moq.max():.0f} units)")
    
    print("\ Saved: category_analysis.png")
    print("="*60 + "\n")



def supplier_analysis(df):
    print("SUPPLIER ANALYSIS")
    
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Top suppliers
    top_suppliers = df['company'].value_counts().head(15)
    axes[0, 0].barh(range(len(top_suppliers)), top_suppliers.values, color='mediumpurple')
    axes[0, 0].set_yticks(range(len(top_suppliers)))
    axes[0, 0].set_yticklabels([s[:40] + '...' if len(s) > 40 else s for s in top_suppliers.index])
    axes[0, 0].set_xlabel('Number of Products')
    axes[0, 0].set_title('Top 15 Suppliers by Product Count')
    axes[0, 0].grid(axis='x', alpha=0.3)
    axes[0, 0].invert_yaxis()
    
    # 2. Supplier years distribution
    axes[0, 1].hist(df['supplier_years'].dropna(), bins=20, color='teal', edgecolor='black', alpha=0.7)
    axes[0, 1].set_xlabel('Years in Business')
    axes[0, 1].set_ylabel('Number of Suppliers')
    axes[0, 1].set_title('Supplier Experience Distribution')
    axes[0, 1].grid(axis='y', alpha=0.3)
    
    # 3. Supplier years vs average rating
    supplier_stats = df.groupby('company').agg({
        'supplier_years': 'first',
        'rating_value': 'mean'
    }).dropna()
    
    axes[1, 0].scatter(supplier_stats['supplier_years'], supplier_stats['rating_value'],
                      alpha=0.6, s=50, c='indianred', edgecolors='black', linewidth=0.5)
    axes[1, 0].set_xlabel('Years in Business')
    axes[1, 0].set_ylabel('Average Rating')
    axes[1, 0].set_title('Supplier Experience vs Rating')
    axes[1, 0].set_ylim(0, 5.5)
    axes[1, 0].grid(True, alpha=0.3)
    
    # 4. Products per supplier distribution
    products_per_supplier = df['company'].value_counts()
    axes[1, 1].hist(products_per_supplier.values, bins=20, color='gold', edgecolor='black', alpha=0.7)
    axes[1, 1].set_xlabel('Products per Supplier')
    axes[1, 1].set_ylabel('Number of Suppliers')
    axes[1, 1].set_title('Products per Supplier Distribution')
    axes[1, 1].grid(axis='y', alpha=0.3)
    axes[1, 1].set_yscale('log')
    
    plt.tight_layout()
    plt.show()
    plt.savefig('data/visualization/supplier_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Print insights
    print(f"\nSupplier Insights:")
    print(f"  Total unique suppliers: {df['company'].nunique()}")
    print(f"  Average products per supplier: {df['company'].value_counts().mean():.2f}")
    print(f"  Max products from single supplier: {df['company'].value_counts().max()}")
    print(f"  Average supplier experience: {df['supplier_years'].mean():.1f} years")
    
    print("Saved: supplier_analysis.png")
    print("="*60 + "\n")


def rating_analysis(df):
    print("RATING & REVIEW ANALYSIS")
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Rating distribution
    axes[0, 0].hist(df['rating_value'].dropna(), bins=20, color='gold', edgecolor='black', alpha=0.7)
    axes[0, 0].set_xlabel('Rating (out of 5)')
    axes[0, 0].set_ylabel('Number of Products')
    axes[0, 0].set_title('Rating Distribution')
    #axes[0, 0].axvline(df['rating_value'].mean(), color='red', linestyle='--', label=f'Mean: {df['rating_value'].mean():.2f}')
    #axes[0, 0].legend()
    axes[0, 0].grid(axis='y', alpha=0.3)

    
    # 2. Review count distribution (log scale)
    review_counts = df['num_reviews'].dropna()
    if len(review_counts) > 0:
        axes[0, 1].hist(review_counts, bins=30, color='lightcoral', edgecolor='black', alpha=0.7)
        axes[0, 1].set_xlabel('Number of Reviews')
        axes[0, 1].set_ylabel('Number of Products')
        axes[0, 1].set_title('Review Count Distribution')
        axes[0, 1].set_yscale('log')
        axes[0, 1].grid(axis='y', alpha=0.3)
    
    # 3. Rating by category
    category_ratings = df.groupby('category')['rating_value'].apply(list)
    axes[1, 0].boxplot([df[df['category'] == cat]['rating_value'].dropna() 
                        for cat in df['category'].unique()],
                       labels=df['category'].unique())
    axes[1, 0].set_ylabel('Rating (out of 5)')
    axes[1, 0].set_title('Rating Distribution by Category')
    axes[1, 0].set_ylim(0, 5.5)
    plt.sca(axes[1, 0])
    plt.xticks(rotation=45, ha='right')
    axes[1, 0].grid(axis='y', alpha=0.3)
    
    # 4. Reviews vs Rating scatter
    valid_data = df[(df['num_reviews'].notna()) & (df['rating_value'].notna())]
    if len(valid_data) > 0:
        axes[1, 1].scatter(valid_data['num_reviews'], valid_data['rating_value'],
                          alpha=0.6, s=30, c='purple', edgecolors='black', linewidth=0.5)
        axes[1, 1].set_xlabel('Number of Reviews')
        axes[1, 1].set_ylabel('Rating (out of 5)')
        axes[1, 1].set_title('Review Count vs Rating')
        axes[1, 1].set_ylim(0, 5.5)
        axes[1, 1].set_xscale('log')
        axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    plt.savefig('data/visualization/rating_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Print insights
    print(f"\n Rating Insights:")
    rated_products = df['rating_value'].notna().sum()
    print(f"  Products with ratings: {rated_products} ({rated_products/len(df)*100:.1f}%)")
    print(f"  Average rating: {df['rating_value'].mean():.2f}/5.0")
    print(f"  Median rating: {df['rating_value'].median():.2f}/5.0")
    
    if df['num_reviews'].notna().sum() > 0:
        print(f"  Average review count: {df['num_reviews'].mean():.0f}")
        print(f"  Max review count: {df['num_reviews'].max():.0f}")
    
    print("\nSaved: rating_analysis.png")
    print("="*60 + "\n")


def moq_analysis(df):
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. MOQ distribution
    axes[0, 0].hist(df["min_order_num"], bins=30, edgecolor='black', alpha=0.7)
    axes[0, 0].set_xlabel('Minimum Order Quantity')
    axes[0, 0].set_ylabel('Number of Products')
    axes[0, 0].set_title('MOQ Distribution (Outliers Removed)')
    axes[0, 0].grid(axis='y', alpha=0.3)
    
    # 2. Average MOQ by category
    category_moq = df.groupby('category')['min_order_num'].mean().sort_values()
    axes[0, 1].barh(range(len(category_moq)), category_moq.values, color='teal')
    axes[0, 1].set_yticks(range(len(category_moq)))
    axes[0, 1].set_yticklabels(category_moq.index)
    axes[0, 1].set_xlabel('Average MOQ (units)')
    axes[0, 1].set_title('Average MOQ by Category')
    axes[0, 1].grid(axis='x', alpha=0.3)
    
    # 3. MOQ vs Price
    valid_data = df[(df['min_order_num'].notna()) & (df['sold_qty'].notna())]
    if len(valid_data) > 0:
        axes[1, 0].scatter(valid_data['min_order_num'], valid_data['sold_qty'],
                          alpha=0.5, s=30, c='green', edgecolors='black', linewidth=0.5)
        axes[1, 0].set_xlabel('Minimum Order Quantity')
        axes[1, 0].set_ylabel('Sold Quantity')
        axes[1, 0].set_title('MOQ vs Sold Quantity')
        axes[1, 0].set_xscale('log')
        axes[1, 0].grid(True, alpha=0.3)
    
    # 4. MOQ by category (box plot)
    moq_by_cat = [df[df['category'] == cat]['min_order_num'].dropna() 
                  for cat in df['category'].unique()]
    axes[1, 1].boxplot(moq_by_cat, labels=df['category'].unique())
    axes[1, 1].set_ylabel('Minimum Order Quantity')
    axes[1, 1].set_title('MOQ Distribution by Category')
    axes[1, 1].set_yscale('log')
    plt.sca(axes[1, 1])
    plt.xticks(rotation=45, ha='right')
    axes[1, 1].grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    plt.savefig('data/visualization/moq_analysis.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Print insights
    print(f"\nMOQ Insights:")
    print(f"  Products with MOQ data: {df['min_order_num'].notna().sum()} ({df['min_order_num'].notna().sum()/len(df)*100:.1f}%)")
    print(f"  Average MOQ: {df['min_order_num'].mean():.0f} units")
    print(f"  Median MOQ: {df['min_order_num'].median():.0f} units")
    print(f"  Min MOQ: {df['min_order_num'].min():.0f} units")
    print(f"  Max MOQ: {df['min_order_num'].max():.0f} units")
    
    print("\nSaved: moq_analysis.png")
    print("="*60 + "\n")


def identify_insights(df):
    """Identify key insights and anomalies."""
    print("="*60)
    print("💡 KEY INSIGHTS & ANOMALIES")
    print("="*60)
    
    insights = []
    
    # 1. Unusually high-priced products
    if df['price_low'].notna().sum() > 0:
        price_threshold = df['price_low'].quantile(0.99)
        high_price = df[df['price_low'] > price_threshold][['title', 'price_low', 'category', 'company']]
        
        if len(high_price) > 0:
            print(f"\n1️⃣ High-Priced Products (>99th percentile: ${price_threshold:.2f}):")
            print(high_price.head(5).to_string(index=False))
            insights.append(f"Found {len(high_price)} premium-priced products (>${price_threshold:.2f})")
    
    # 2. Products with many reviews but low ratings
    valid_reviews = df[(df['num_reviews'].notna()) & (df['rating_value'].notna())]
    if len(valid_reviews) > 0:
        low_rated_popular = valid_reviews[
            (valid_reviews['num_reviews'] > valid_reviews['num_reviews'].quantile(0.75)) &
            (valid_reviews['rating_value'] < 3.5)
        ][['title', 'rating_value', 'num_reviews', 'company']]
        
        if len(low_rated_popular) > 0:
            print(f"\n2️⃣ Popular but Low-Rated Products:")
            print(low_rated_popular.head(5).to_string(index=False))
            insights.append(f"Found {len(low_rated_popular)} products with many reviews but low ratings")
    
    # 3. Very high MOQ products
    if df['min_order_num'].notna().sum() > 0:
        moq_threshold = df['min_order_num'].quantile(0.95)
        high_moq = df[df['min_order_num'] > moq_threshold][['title', 'min_order_num', 'price_low', 'category']]
        
        if len(high_moq) > 0:
            print(f"\n3️⃣ High MOQ Products (>95th percentile: {moq_threshold:.0f} units):")
            print(high_moq.head(5).to_string(index=False))
            insights.append(f"Found {len(high_moq)} products requiring bulk orders (>{moq_threshold:.0f} units)")
    
    # 4. Suppliers dominating multiple categories
    supplier_categories = df.groupby('company')['category'].nunique()
    multi_cat_suppliers = supplier_categories[supplier_categories > 1].sort_values(ascending=False)
    
    if len(multi_cat_suppliers) > 0:
        print(f"\n4️⃣ Suppliers in Multiple Categories:")
        for supplier, cat_count in multi_cat_suppliers.head(10).items():
            product_count = len(df[df['company'] == supplier])
            print(f"  {supplier[:50]:50s} - {cat_count} categories, {product_count} products")
        insights.append(f"Found {len(multi_cat_suppliers)} suppliers operating in multiple categories")
    
    # 5. Category with best value (low price, high rating)
    category_value = df.groupby('category').agg({
        'price_low': 'mean',
        'rating_value': 'mean'
    }).dropna()
    
    if len(category_value) > 0:
        # Calculate value score (high rating / low price)
        category_value['value_score'] = category_value['rating_value'] / (category_value['price_low'] + 1)
        best_value = category_value.sort_values('value_score', ascending=False)
        
        print(f"\n5️⃣ Best Value Categories (Rating/Price Ratio):")
        for category, row in best_value.iterrows():
            print(f"  {category:20s} - Avg Price: ${row['price_low']:.2f}, Avg Rating: {row['rating_value']:.2f}/5")
        insights.append(f"Best value category: {best_value.index[0]}")
    
    # 6. Products with sold data
    sold_data = df[df['sold_qty'].notna()]
    if len(sold_data) > 0:
        top_sellers = sold_data.nlargest(10, 'sold_qty')[['title', 'sold_qty', 'price_low', 'category']]
        print(f"\n6️⃣ Top-Selling Products:")
        print(top_sellers.to_string(index=False))
        insights.append(f"Tracked sales data for {len(sold_data)} products")
    
    print("\n" + "="*60 + "\n")
    
    return insights

def analyze_and_save(df, output_dir="data/visualization"):
    """
    Combines descriptive statistics and key insights into one report.
    Prints results to console and saves to a single file.
    """

    os.makedirs(output_dir, exist_ok=True)
    file_path = os.path.join(output_dir, "combined_analysis_report.txt")

    # Prepare text output container
    output_lines = []
    output_lines.append("="*80)
    output_lines.append("📊 COMBINED ANALYSIS REPORT")
    output_lines.append("="*80 + "\n")

    # Helper: descriptive stats for any subset
    def descriptive_stats(sub_df, category_name="Combined Data"):
        lines = []
        lines.append(f"\n\n{'='*60}")
        lines.append(f" DESCRIPTIVE STATS - {category_name}")
        lines.append(f"{'='*60}")
        lines.append(f"Number of products: {len(sub_df)}")
        lines.append(f"Unique suppliers: {sub_df['company'].nunique()}\n")

        # Price stats
        if 'price_low' in sub_df.columns and sub_df['price_low'].notna().sum() > 0:
            price_stats = sub_df['price_low'].describe()
            lines.append(" Price Statistics (USD):")
            lines.append(f"  Mean:    ${price_stats['mean']:.2f}")
            lines.append(f"  Median:  ${price_stats['50%']:.2f}")
            lines.append(f"  Min:     ${price_stats['min']:.2f}")
            lines.append(f"  Max:     ${price_stats['max']:.2f}")
            lines.append(f"  Std Dev: ${price_stats['std']:.2f}\n")

        # Rating stats
        if 'rating_value' in sub_df.columns and sub_df['rating_value'].notna().sum() > 0:
            rating_stats = sub_df['rating_value'].describe()
            lines.append(" Rating Statistics:")
            lines.append(f"  Mean:    {rating_stats['mean']:.2f}/5")
            lines.append(f"  Median:  {rating_stats['50%']:.2f}/5")
            lines.append(f"  Min:     {rating_stats['min']:.2f}/5")
            lines.append(f"  Max:     {rating_stats['max']:.2f}/5\n")

        # MOQ stats
        if 'min_order_num' in sub_df.columns and sub_df['min_order_num'].notna().sum() > 0:
            moq_stats = sub_df['min_order_num'].describe()
            lines.append(" Minimum Order Quantity Statistics:")
            lines.append(f"  Mean:    {moq_stats['mean']:.0f} units")
            lines.append(f"  Median:  {moq_stats['50%']:.0f} units")
            lines.append(f"  Min:     {moq_stats['min']:.0f} units")
            lines.append(f"  Max:     {moq_stats['max']:.0f} units\n")

        # Top suppliers
        lines.append("Top 10 Suppliers:")
        top_suppliers = sub_df['company'].value_counts().head(10)
        for idx, (company, count) in enumerate(top_suppliers.items(), 1):
            lines.append(f"  {idx:2d}. {company[:50]:50s} ({count} products)")
        
        return "\n".join(lines)

    # Helper: insights
    def identify_insights(sub_df, category_name="Combined Data"):
        lines = []
        lines.append(f"\n\n{'='*60}")
        lines.append(f" KEY INSIGHTS - {category_name}")
        lines.append(f"{'='*60}")

        # High-priced products
        if sub_df['price_low'].notna().sum() > 0:
            price_threshold = sub_df['price_low'].quantile(0.99)
            high_price = sub_df[sub_df['price_low'] > price_threshold][['title', 'price_low', 'category', 'company']]
            if len(high_price) > 0:
                lines.append(f"\n1️ High-Priced Products (>99th percentile: ${price_threshold:.2f}):")
                lines.append(high_price.head(5).to_string(index=False))

        # Popular but low-rated
        valid_reviews = sub_df[(sub_df['num_reviews'].notna()) & (sub_df['rating_value'].notna())]
        if len(valid_reviews) > 0:
            low_rated_popular = valid_reviews[
                (valid_reviews['num_reviews'] > valid_reviews['num_reviews'].quantile(0.75)) &
                (valid_reviews['rating_value'] < 3.5)
            ][['title', 'rating_value', 'num_reviews', 'company']]
            if len(low_rated_popular) > 0:
                lines.append(f"\n2 Popular but Low-Rated Products:")
                lines.append(low_rated_popular.head(5).to_string(index=False))

        # High MOQ
        if sub_df['min_order_num'].notna().sum() > 0:
            moq_threshold = sub_df['min_order_num'].quantile(0.95)
            high_moq = sub_df[sub_df['min_order_num'] > moq_threshold][['title', 'min_order_num', 'price_low', 'category']]
            if len(high_moq) > 0:
                lines.append(f"\n3️High MOQ Products (>95th percentile: {moq_threshold:.0f} units):")
                lines.append(high_moq.head(5).to_string(index=False))

        # Suppliers across categories
        supplier_categories = sub_df.groupby('company')['category'].nunique()
        multi_cat_suppliers = supplier_categories[supplier_categories > 1].sort_values(ascending=False)
        if len(multi_cat_suppliers) > 0:
            lines.append(f"\n4️Multi-Category Suppliers:")
            for supplier, cat_count in multi_cat_suppliers.head(10).items():
                lines.append(f"  {supplier[:50]:50s} - {cat_count} categories")

        # Best value category
        category_value = sub_df.groupby('category').agg({
            'price_low': 'mean',
            'rating_value': 'mean'
        }).dropna()
        if len(category_value) > 0:
            category_value['value_score'] = category_value['rating_value'] / (category_value['price_low'] + 1)
            best_value = category_value.sort_values('value_score', ascending=False).head(5)
            lines.append(f"\n5️Best Value Categories (Rating/Price Ratio):")
            for category, row in best_value.iterrows():
                lines.append(f"  {category:20s} - Avg Price: ${row['price_low']:.2f}, Avg Rating: {row['rating_value']:.2f}/5")

        # Top-selling products
        sold_data = sub_df[sub_df['sold_qty'].notna()]
        if len(sold_data) > 0:
            top_sellers = sold_data.nlargest(10, 'sold_qty')[['title', 'sold_qty', 'price_low', 'category']]
            lines.append(f"\n6️Top-Selling Products:")
            lines.append(top_sellers.to_string(index=False))
        
        return "\n".join(lines)

    # Run for full dataset
    output_lines.append(descriptive_stats(df))
    output_lines.append(identify_insights(df))

    # Run for each category
    if 'category' in df.columns:
        for cat in df['category'].dropna().unique():
            sub_df = df[df['category'] == cat]
            output_lines.append(descriptive_stats(sub_df, cat))
            output_lines.append(identify_insights(sub_df, cat))

    # Combine + save
    final_report = "\n".join(output_lines)
    print(final_report)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(final_report)
    
    print(f"\n Combined report saved at: {file_path}\n")

def boxplot_price(data, categories):
    # Boxplot of price_low and price_high
    name="data/visualization/combined_priceboxplot.png"
    fig, axes = plt.subplots(2, 2, figsize=(14, 8))
    axes = axes.flatten()
    plot_title_suffix="Price Range Distribution"
    for i,ax in zip(categories,axes):
        # Use seaborn boxplot:
        # - x: The type of price (low or high)
        # - y: The value of the price
        # - hue: The category (this separates the boxes for each category)
        df=data[data["category"]==i]
        sns.boxplot(data=df[['price_low', 'price_high']], palette='viridis', ax=ax)
        # Set titles and labels for the current subplot
        ax.set_title(f'Price Range Distribution for {i}', fontsize=14)
    fig.suptitle(f"Numeric Column Distributions{plot_title_suffix}", fontsize=20, y=1.02)
    # Adjusts spacing to prevent titles/labels from overlapping
    plt.tight_layout(pad=3.0, rect=[0, 0, 1, 0.98])   
    # The crucial step: Save the main 'fig' object
    plt.savefig(name, dpi=300, bbox_inches='tight')   
    print(f"Successfully saved combined plot to: {os.path.abspath(name)}")
    #plt.title(f'Price Range Distribution for {i}')
    plt.show()
    plt.close()
    print("="*60 + "\n")

def main():
    all_files = glob.glob("data/*.csv")  # assumes all CSVs are in 'data' folder
    dfs = []

    for file in all_files:
        df = pd.read_csv(file)
        # optionally, extract category from filename
        category = file.split('/')[-1].replace('_products.csv','')
        df['category'] = category
        dfs.append(df)

    # Combine all categories
    data = pd.concat(dfs, ignore_index=True)
    # clean data
    cleaner=df_Cleaner("All")
    data=cleaner.run(data)
    data
    data= data.drop_duplicates()
    print("=="*60)
    print(data.head())
    print("=="*60)
    print(data.describe(include="all"))
    print("=="*60)
    print(data.info())
    print("=="*60)
    print(data.isna().sum())
    print("=="*60)
    print("\nNumber of products:", len(data))
    print("Number of unique categories:", data['category'].nunique() if 'category' in data.columns else "No category column")
    print("Number of unique companies:", data['company'].nunique())
    print("\nProducts by Category:",data['category'].value_counts().to_string())
    print("=="*60)
    categories=data['category'].unique()

    # Correlation Analysis
    correlation_analysis(data)
    # Distribution analysis for all categories
    print("="*60)
    print("Distribution Analysis of Combined Data")
    distribution_analysis(data,numeric_cols)
    for i in categories:
        print("*"*60)
        print(f"Distribution Analysis of {i}")
        distribution_analysis(data,numeric_cols,i)
    #Price low and high distribution
    boxplot_price(data,categories)
    #Price Analysis
    price_analysis(data)
    for category in data['category'].unique():
        price_analysis(data, category=category)
    plot_price_sold(data,categories)
    # Category Analysis
    category_analysis(data)
    # Supplier Analysis
    supplier_analysis(data)
    #Rating Analysis
    rating_analysis(data)
    #MOQ analysis
    moq_analysis(data)
    #Insights and Summary
    analyze_and_save(data)

if __name__ == "__main__":
    main()


