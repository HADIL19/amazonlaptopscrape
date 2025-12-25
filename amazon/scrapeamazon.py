import json
import time
import random
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

def get_amazon_laptops(pages=3, retry_limit=3):
    all_laptops = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        for page_num in range(1, pages + 1):
            retry_count = 0
            success = False
            url = f"https://www.amazon.com/s?k=laptop&page={page_num}"
            
            while retry_count < retry_limit and not success:
                try:
                    page.goto("https://www.amazon.com/", timeout=30000)
                    time.sleep(random.uniform(2, 5))  # mimic human behavior
                    page.goto(url, timeout=30000)
                    time.sleep(random.uniform(3, 6))

                    content = page.content()
                    soup = BeautifulSoup(content, "html.parser")

                    # Check for Captcha
                    if "Enter the characters you see below" in content:
                        print(f"Captcha detected on page {page_num}, retrying...")
                        retry_count += 1
                        time.sleep(random.uniform(30, 60))
                        continue

                    items = soup.find_all("div", {"data-component-type": "s-search-result"})
                    for item in items:
                        laptop = {}
                        # Title
                        title_element = item.select_one("h2 a span")
                        laptop["title"] = title_element.text.strip() if title_element else "N/A"
                        # Price
                        price_whole = item.select_one(".a-price-whole")
                        price_fraction = item.select_one(".a-price-fraction")
                        if price_whole:
                            laptop["price"] = price_whole.text.strip()
                            if price_fraction:
                                laptop["price"] += price_fraction.text.strip()
                        else:
                            laptop["price"] = "N/A"
                        # Link
                        link_element = item.select_one("h2 a")
                        laptop["link"] = "https://www.amazon.com" + link_element['href'] if link_element else "N/A"
                        # Image
                        image_element = item.select_one(".s-image")
                        laptop["image"] = image_element['src'] if image_element else "N/A"

                        all_laptops.append(laptop)

                    print(f"Extracted {len(items)} laptops from page {page_num}")
                    success = True

                except Exception as e:
                    print(f"Error on page {page_num}: {e}")
                    retry_count += 1
                    time.sleep(random.uniform(10, 30))

            time.sleep(random.uniform(5, 10))  # extra delay to mimic human browsing

        browser.close()

    return all_laptops

def save_to_json(laptops, filename='laptops.json'):
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(laptops, f, ensure_ascii=False, indent=4)
    print(f"Data saved to {filename}")

def main():
    print("Starting Amazon laptop scraping...")
    laptops = get_amazon_laptops(pages=2, retry_limit=3)
    if laptops:
        save_to_json(laptops)
    else:
        print("No laptops found.")

if __name__ == "__main__":
    main()
