import pandas as pd
import numpy as np
import re
import matplotlib.pyplot as plt
import seaborn as sns

class df_Cleaner:
    def __init__(self,keyword):
        self.keyword=keyword
    def clean_price(self,p):
        if pd.isna(p): 
            return np.nan
        p = p.replace('$', '').strip()
        p = p.replace(',', '').strip()
        if '-' in p:
            low, high = p.split('-')
            return (float(low), float(high))
        else:
            val = float(p)
            return (val, val)

    def clean_sold(self,s):
        if pd.isna(s):
            return 0
        nums = ''.join(ch for ch in s if ch.isdigit())
        return int(nums) if nums else 0

    def extract_rating(self,r):
        if pd.isna(r):
            return np.nan
        match = re.search(r'(\d+(\.\d+)?)\/5', r)
        return float(match.group(1)) if match else np.nan

    def extract_num_reviews(self,r):
        if pd.isna(r):
            return 0
        match = re.search(r'\(?(\d+)\s*reviews?\)?', r, re.I)  # matches "23 reviews" or "(23 reviews)"
        if not match:
            # fallback if format is just "(344)" or "344"
            match = re.search(r'\(?(\d+)\)?', r)
        return int(match.group(1)) if match else 0

    def clean_min_order(self,moq):
        if pd.isna(moq):
            return 1
        match = re.search(r'(\d+(\.\d+)?)', moq)
        return int(match.group(1)) if match else 1
    
    def detect_and_handle_outliers_smart(self,df):
        df_filtered = df.copy()
        outliers_removed = []
        rules = {
            'electronics': {
                'max_price': 15000,
                'multiplier': 15,
                'description': 'Consumer electronics'
            },
            'smartphone': {
                'max_price': 10000,
                'multiplier': 20,
                'description': 'Mobile phones'
            },
            'textiles': {
                'max_price': 2000,
                'multiplier': 25,
                'description': 'Textile/fabric products'
            },
            'industrial_machinery': {
                'max_price': 1000000, 
                'multiplier': 50,       
                'description': 'Heavy industrial equipment'
            }
        }
        
        for category in df['category'].unique():
            cat_data = df[df['category'] == category].copy()
            
            # Calculate reasonable price threshold
            # Using percentile approach: anything > 5x the 75th percentile is suspicious
            P75 = cat_data['price_low'].quantile(0.75)
            P95 = cat_data['price_low'].quantile(0.95)
            median_price = cat_data['price_low'].median()
            
            # Define "extreme" as either:
            # 1. > 10x median price, OR
            # 2. > 5x P75 price
            statistical_threshold = max(median_price * rules[category]['multiplier'], P75*rules[category]['multiplier'])
            absolute_threshold = rules[category]['max_price']
            
            # Use the MORE CONSERVATIVE (higher) of the two
            threshold = max(statistical_threshold, absolute_threshold)
            
            # Find suspicious items: HIGH price AND zero sales
            suspicious = cat_data[
                (cat_data['price_low'] > threshold) &
                (cat_data['sold_qty'].fillna(0) == 0)
            ]
            #print(suspicious)
            
            if len(suspicious) > 0:
                print(f"\n{category}:")
                print(f"  Median price: ${median_price:.2f}")
                print(f"  75th percentile: ${P75:.2f}")
                print(f"  95th percentile: ${P95:.2f}")
                print(f"  Extreme threshold: ${threshold:.2f}")
                print(f"  Suspicious items: {len(suspicious)} ({len(suspicious)/len(cat_data)*100:.1f}%)")
                
                # Show examples
                print(f"\n  Examples of suspicious listings:")
                for _, row in suspicious.nlargest(3, 'price_low').iterrows():
                    print(f"    💰 ${row['price_low']:>10,.2f} | Sold: {row['sold_qty']:>3.0f} | {row['title'][:50]}...")
                
                outliers_removed.extend(suspicious.index.tolist())
        
        # Remove suspicious items
        df_filtered = df_filtered.drop(outliers_removed)
        
        print(f"\n{'='*60}")
        print(f"FILTERING SUMMARY")
        print(f"{'='*60}")
        print(f"  Original products: {len(df):,}")
        print(f"  Suspicious removed: {len(outliers_removed):,} ({len(outliers_removed)/len(df)*100:.1f}%)")
        print(f"  Final products: {len(df_filtered):,}")
        
        # Create comparison visualization
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # 1. Before: Price vs Sold Qty (with outliers highlighted)
        for category in df['category'].unique():
            cat_data = df[df['category'] == category]
            normal = cat_data[~cat_data.index.isin(outliers_removed)]
            outlier = cat_data[cat_data.index.isin(outliers_removed)]
            
            # Plot normal points
            axes[0, 0].scatter(normal['price_low'], normal['sold_qty'].fillna(0), 
                            alpha=0.6, s=30, label=f'{category} (normal)')
            
            # Plot outlier points
            if len(outlier) > 0:
                axes[0, 0].scatter(outlier['price_low'], outlier['sold_qty'].fillna(0), 
                                marker='x', s=100, c='red', linewidths=2)
        
        axes[0, 0].set_xlabel('Price (USD)')
        axes[0, 0].set_ylabel('Sold Quantity')
        axes[0, 0].set_title('Price vs Sales (Red X = Suspicious Listings)')
        axes[0, 0].legend(fontsize=8)
        axes[0, 0].set_xscale('log')
        axes[0, 0].set_yscale('log')
        axes[0, 0].grid(True, alpha=0.3)
        
        # 2. After: Clean data
        for category in df_filtered['category'].unique():
            cat_data = df_filtered[df_filtered['category'] == category]
            axes[0, 1].scatter(cat_data['price_low'], cat_data['sold_qty'].fillna(0), 
                            alpha=0.6, s=30, label=category)
        
        axes[0, 1].set_xlabel('Price (USD)')
        axes[0, 1].set_ylabel('Sold Quantity')
        axes[0, 1].set_title('Price vs Sales (After Cleaning)')
        axes[0, 1].legend(fontsize=8)
        axes[0, 1].set_xscale('log')
        axes[0, 1].set_yscale('log')
        axes[0, 1].grid(True, alpha=0.3)
        
        # 3. Price distribution comparison - Before
        axes[1, 0].hist(df['price_low'].dropna(), bins=50, color='red', alpha=0.5, 
                    label='With suspicious', edgecolor='black')
        axes[1, 0].hist(df_filtered['price_low'].dropna(), bins=50, color='green', alpha=0.5, 
                    label='Cleaned', edgecolor='black')
        axes[1, 0].set_xlabel('Price (USD)')
        axes[1, 0].set_ylabel('Frequency')
        axes[1, 0].set_title('Price Distribution Comparison')
        axes[1, 0].legend()
        axes[1, 0].set_yscale('log')
        axes[1, 0].grid(axis='y', alpha=0.3)
        
        # 4. Category-wise comparison
        categories = df['category'].unique()
        x_pos = np.arange(len(categories))
        
        before_counts = [len(df[df['category'] == cat]) for cat in categories]
        after_counts = [len(df_filtered[df_filtered['category'] == cat]) for cat in categories]
        removed_counts = [b - a for b, a in zip(before_counts, after_counts)]
        
        axes[1, 1].bar(x_pos - 0.2, before_counts, 0.4, label='Original', color='lightcoral')
        axes[1, 1].bar(x_pos + 0.2, after_counts, 0.4, label='After cleaning', color='lightgreen')
        
        axes[1, 1].set_xticks(x_pos)
        axes[1, 1].set_xticklabels(categories, rotation=45, ha='right')
        axes[1, 1].set_ylabel('Number of Products')
        axes[1, 1].set_title('Products per Category (Before vs After)')
        axes[1, 1].legend()
        axes[1, 1].grid(axis='y', alpha=0.3)
        
        # Add removed count labels
        for i, (cat, removed) in enumerate(zip(categories, removed_counts)):
            if removed > 0:
                axes[1, 1].text(i, before_counts[i], f'-{removed}', 
                            ha='center', va='bottom', fontsize=9, color='red')
        plt.tight_layout()
        plt.show()
        plt.savefig("web_scraper_final/data/visualization/outliers.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"\nSaved: outliers.png")
        print("="*60 + "\n")
        
        # Create detailed outlier report
        outlier_details = []
        for idx in outliers_removed:
            row = df.loc[idx]
            outlier_details.append({
                'category': row['category'],
                'title': row['title'],
                'price': row['price_low'],
                'sold': row['sold_qty'],
                'company': row['company'],
                'rating': row.get('rating_value', None)
            })
        
        return df_filtered, outlier_details

    def run(self,df):
        print("cleaning started")
        print(df.columns)
        df['price_range'] = df['price'].apply(self.clean_price)
        df['price_low'] = df['price_range'].apply(lambda x: x[0] if isinstance(x, tuple) else np.nan)
        df['price_high'] = df['price_range'].apply(lambda x: x[1] if isinstance(x, tuple) else np.nan)
        df.drop(columns=['price_range'], inplace=True)
        df['rating_value'] = df['rating'].apply(self.extract_rating)
        df['sold_qty'] = df['sold'].apply(self.clean_sold)
        df['num_reviews'] = df['rating'].apply(self.extract_num_reviews)
        df['min_order_num'] = df['min_order'].apply(self.clean_min_order)
        df['supplier_years'] = df['supplier_info'].str.extract(r'(\d+)').astype(float)

        df = df[['title', 'category' ,'company', 'supplier_years','price_low', 'price_high', 'min_order_num','sold_qty', 'rating_value', 'num_reviews', 'link']]
        df,out=self.detect_and_handle_outliers_smart(df)
        out_df=pd.DataFrame(out)
        print("Outliers removed: ")
        print(out_df)
        df.to_csv(f"/Users/amar/Documents/Course/Gen AI/Web_Scraper_B2B_Marketplace/web_scraper_final/data/clean_data/{self.keyword}_cleaned.csv")
        return df


