import time
import requests
import pandas as pd
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import random
import re

BASE_URL = "https://www.alibaba.com"
CATEGORY_URL = "https://www.alibaba.com/trade/search?fsb=y&IndexArea=product_en&CatId=&searchText="

def get_page_content(url):
    """Try static request first for speed."""
    headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",}
    print(f"Sending static request to {url}...")
    res = requests.get(url, headers=headers)
    if res.status_code == 200 and "html" in res.headers.get("Content-Type", ""):
        print(f"Static request successful! Status Code: {res.status_code}")
        return res.text
    print(f"Static request failed. Status Code: {res.status_code}")
    time.sleep(3)
    return None

def parse_products(html):
    soup = BeautifulSoup(html, "html.parser")
    products = []
    seen=set()
    #product cards that have title + link inside them
    product_containers = []
    print("Parsing product containers...")

    for tag in soup.find_all(["div", "li"], class_=re.compile(r"(product|card|offer)", re.I)):
        if tag.find("h2", class_=re.compile(r"search.*title", re.I)) or tag.find("a", href=re.compile(r"/product-detail/")):
            product_containers.append(tag)
    print(f"Found {len(product_containers)} product containers.")

    for item in product_containers:
        # --- Title & Link ---
        title_tag = item.find("h2", class_=re.compile(r"search.*title", re.I))
        if not title_tag:
            title_tag = item.find("a", href=re.compile(r"/product-detail/"))
        a_tag = title_tag.find("a") if title_tag and title_tag.name != "a" else title_tag

        title = a_tag.get_text(" ", strip=True) if a_tag else None
        if not title:
            continue
        
        link = None
        if a_tag and a_tag.get("href"):
            link = a_tag["href"]
            if link.startswith("//"):
                link = "https:" + link
            elif not link.startswith("http"):
                link = BASE_URL + link
        if link in seen:
            continue
        seen.add(link)
        # --- Price ---
        price_tag = item.find("div", class_=re.compile(r"price-price-main|price-main$", re.I))
        price = price_tag.get_text(strip=True) if price_tag else None

        # --- MOQ ---
        moq_tag = item.find(["div", "span"], string=re.compile(r"Min\. order", re.I))
        moq = moq_tag.get_text(strip=True) if moq_tag else None

        # --- Rating ---
        rating_tag = item.find(["span", "div"], class_=re.compile(r"(review|rating)", re.I))
        rating = rating_tag.get_text(strip=True) if rating_tag else None

        # --- Sold Quantity ---
        sold_tag = item.find(["div", "span"],string=re.compile(r"\b[\d,]+\s*(sold|sales?)\b", re.I))
        sold = sold_tag.get_text(strip=True) if sold_tag else None
        print("*"*60)
        #print(sold_tag)
        print(sold)
        print("*"*60)

        # --- Company ---
        company_tag = item.find("a", class_=re.compile(r"(company|supplier)", re.I))
        company = company_tag.get_text(strip=True) if company_tag else None

        # --- Supplier Info ---
        supplier_info_tag = item.find("span", string=re.compile(r"\d+\s*yr", re.I))
        supplier_info = supplier_info_tag.get_text(strip=True) if supplier_info_tag else None


        # Safety filter: Only add if it actually has a title and link
        if title and link:
            products.append({
                "title": title,
                "price": price,
                "rating":rating,
                "sold":sold,
                "min_order": moq,
                "company": company,
                "supplier_info": supplier_info,
                "link": link
            })
    print(f"Parsed {len(products)} products.")

    return products

def get_next_page(soup):
    """Detect next page URL (supports span, button, etc.)."""
    print("Looking for the next page...")

    next_btn = soup.select_one(".pagination-item.next")
    if not next_btn:
        print("No 'Next' button found. Reached last page.")
        return None
    # Try to find an <a> wrapper
    parent_link = next_btn.find_parent("a", href=True)
    if parent_link and parent_link["href"]:
        href = parent_link["href"]
    else:
        # If no <a>, try to get href directly from button (rare)
        href = next_btn.get("href")

    if not href:
        print("Coudn't find the next button")
        return None

    # Normalize the link
    if href.startswith("//"):
        href = "https:" + href
    elif not href.startswith("http"):
        href = BASE_URL + href

    print(f"Next page found: {href}")
    return href

def fetch_dynamic_page(url):
    """Use Playwright for JS-rendered or paginated content."""
    print(f"Fetching dynamic page content from {url}...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, args=[
            "--disable-blink-features=AutomationControlled",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--disable-infobars",
            "--start-maximized"
        ])

        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent=random.choice([
                # rotate a few real UA strings
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"
            ]),
            locale="en-US",
            color_scheme="light",
            timezone_id="Asia/Kolkata",
        )

        page = context.new_page()
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            #manual captcha solving
            print("If you see CAPTCHA, solve it now!")
            print("waiting 30 seconds")
            time.sleep(30)
            # Scroll to load lazy content
            print("Scrolling to load content...")
            for i in range(5):  # More scrolls
                scroll_y = (i + 1) * 400
                page.evaluate(f"window.scrollTo(0, {scroll_y})")
                time.sleep(1.5)
            # Scroll back to top to see all products
            page.evaluate("window.scrollTo(0, 0)")
            time.sleep(2)
            """# 👇 Add human-like delays and scrolling
            page.wait_for_timeout(random.randint(2000, 4000))
            page.mouse.wheel(0, random.randint(800, 1500))
            page.wait_for_timeout(random.randint(1000, 2000))
            page.mouse.wheel(0, random.randint(1200, 1800))"""
            #page.wait_for_selector(".searchx-product-title", timeout=45000) 
            html = page.content()
            # Debug
            #debug_page_content(html)
        except Exception as e:
            print("Failed to load page:", e)
            html = ""
        finally:
            browser.close()
        return html

def needs_javascript(html):
    """Check if page needs JavaScript rendering."""
    if not html or len(html) < 10000:
        return True
    
    # Check for common indicators
    indicators = [
        "product",
        "card",
        "offer",
    ]
    
    return not any(indicator in html.lower() for indicator in indicators)
    
def scrape_alibaba_category(url, max_pages=3):
    """Main scraping logic."""
    all_products = []
    current_url = url

    for i in range(max_pages):
        print(f"Scraping page {i+1}: {current_url}")
        #html = get_page_content(current_url)
        #if not html or needs_javascript(html):
        #print("Static scrape failed, switching to Playwright...")
        html = fetch_dynamic_page(current_url)
        name=f"data/raw_html/{keyword}{i}.html"
        if not html:
            print(f"Failed to fetch page {i+1}. Skipping...")
            continue

        print(f"Saving raw HTML for page {i+1} to {name}...")
        with open(name, "w", encoding="utf-8") as f:
            f.write(html)

        soup = BeautifulSoup(html, "html.parser")
        print(f"Parsing products from page {i+1}...")
        products = parse_products(html)
        all_products.extend(products)

        next_page = get_next_page(soup)
        if not next_page:
            print("No more pages found.")
            break
        current_url = next_page
        time.sleep(2)  # polite delay
    return all_products

if __name__ == "__main__":
    keyword=input("enter search keyword: ")
    if not keyword:
        keyword="industrial+machinery"
    keyword=keyword.replace(" ","+")
    CATEGORY_URL+=keyword
    keyword=keyword.replace("+","_")

    print("Starting the scraping process...")
    data = scrape_alibaba_category(CATEGORY_URL, max_pages=3)
    df = pd.DataFrame(data)

    df_name=f'data/{keyword}_products.csv'
    print(f"Saving data to {df_name}...")
    df.to_csv(df_name, index=False)
    print(f"Scraped {len(df)} products. Saved to {keyword}_products.csv")
