import asyncio
from playwright.async_api import async_playwright
import json
import time

async def search_iphone_16_pro():
    """
    Search for iPhone 16 Pro with black color and 256GB memory on Apple website
    """
    
    async with async_playwright() as p:
        # Launch browser with headless=False to see the automation
        browser = await p.chromium.launch(
            headless=False,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-web-security"
            ]
        )
        
        # Create context with realistic settings
        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        
        # Add init scripts to avoid detection
        await context.add_init_script("Object.defineProperty(navigator, 'webdriver', { get: () => false });")
        await context.add_init_script("Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });")
        
        # Create new page
        page = await context.new_page()
        
        try:
            print("🍎 Opening Apple website...")
            await page.goto("https://www.apple.com", timeout=30000)
            await page.wait_for_load_state("networkidle")
            
            print("📱 Navigating to iPhone section...")
            # Look for iPhone link in navigation
            try:
                # Wait for and click on iPhone in navigation
                await page.wait_for_selector('nav a[href*="iphone"], .globalnav-link-iphone', timeout=10000)
                await page.click('nav a[href*="iphone"], .globalnav-link-iphone')
            except:
                # Alternative approach - search for iPhone
                print("🔍 Using search to find iPhone...")
                search_button = page.locator('.globalnav-search-button, [data-analytics-title="search"]')
                if await search_button.count() > 0:
                    await search_button.click()
                    await page.fill('.globalnav-searchfield-input, input[type="search"]', 'iPhone')
                    await page.keyboard.press('Enter')
            
            await page.wait_for_load_state("networkidle")
            await asyncio.sleep(2)
            
            print("🔍 Looking for iPhone 16 Pro...")
            # Try multiple approaches to find iPhone 16 Pro
            iphone_16_pro_found = False
            
            # Method 1: Look for direct links
            selectors_to_try = [
                'a[href*="iphone-16-pro"]',
                'a:has-text("iPhone 16 Pro")',
                '.tile:has-text("iPhone 16 Pro") a',
                '.product-tile:has-text("iPhone 16 Pro") a'
            ]
            
            for selector in selectors_to_try:
                try:
                    elements = page.locator(selector)
                    if await elements.count() > 0:
                        print(f"✅ Found iPhone 16 Pro link with selector: {selector}")
                        await elements.first.click()
                        iphone_16_pro_found = True
                        break
                except:
                    continue
            
            # Method 2: Direct navigation if not found
            if not iphone_16_pro_found:
                print("🔗 Navigating directly to iPhone 16 Pro page...")
                await page.goto("https://www.apple.com/iphone-16-pro/", timeout=30000)
            
            await page.wait_for_load_state("networkidle")
            await asyncio.sleep(3)
            
            print("🎨 Looking for Black color option...")
            # Try to find and select black color
            black_selectors = [
                '[data-color*="black"], [data-color*="Black"]',
                'button:has-text("Black")',
                '.colornav-item:has-text("Black")',
                '[aria-label*="Black"]',
                '.color-black, .color-naturalblack'
            ]
            
            black_found = False
            for selector in black_selectors:
                try:
                    elements = page.locator(selector)
                    if await elements.count() > 0:
                        print(f"✅ Found black color option: {selector}")
                        await elements.first.click()
                        await asyncio.sleep(2)
                        black_found = True
                        break
                except:
                    continue
            
            if not black_found:
                print("⚠️ Black color option not found with standard selectors")
            
            print("💾 Looking for 256GB storage option...")
            # Try to find and select 256GB storage
            storage_selectors = [
                'button:has-text("256GB")',
                '[data-capacity*="256"], [data-storage*="256"]',
                '.capacity-256gb, .storage-256gb',
                '[aria-label*="256GB"]',
                'label:has-text("256GB")'
            ]
            
            storage_found = False
            for selector in storage_selectors:
                try:
                    elements = page.locator(selector)
                    if await elements.count() > 0:
                        print(f"✅ Found 256GB storage option: {selector}")
                        await elements.first.click()
                        await asyncio.sleep(2)
                        storage_found = True
                        break
                except:
                    continue
            
            if not storage_found:
                print("⚠️ 256GB storage option not found with standard selectors")
            
            # Take a screenshot for verification
            await page.screenshot(path="iphone_16_pro_selection.png", full_page=True)
            print("📸 Screenshot saved as iphone_16_pro_selection.png")
            
            # Try to get price information
            print("💰 Looking for price information...")
            price_selectors = [
                '.price, .pricing',
                '[data-analytics*="price"]',
                '.price-point, .current-price',
                '.rf-price, .as-price'
            ]
            
            for selector in price_selectors:
                try:
                    price_elements = page.locator(selector)
                    if await price_elements.count() > 0:
                        price_text = await price_elements.first.text_content()
                        if price_text and '$' in price_text:
                            print(f"💰 Price found: {price_text.strip()}")
                            break
                except:
                    continue
            
            # Get current page information
            current_url = page.url
            page_title = await page.title()
            print(f"🌐 Current page: {page_title}")
            print(f"🔗 URL: {current_url}")
            
            # Look for product details
            print("📋 Product details:")
            detail_selectors = [
                '.hero-headline, h1',
                '.hero-subhead, .product-description',
                '.color-name, .capacity-info'
            ]
            
            for selector in detail_selectors:
                try:
                    elements = page.locator(selector)
                    if await elements.count() > 0:
                        text = await elements.first.text_content()
                        if text and text.strip():
                            print(f"ℹ️ {text.strip()}")
                except:
                    continue
            
            # Wait to see the final result
            print("⏳ Waiting 5 seconds to view the result...")
            await asyncio.sleep(5)
            
        except Exception as e:
            print(f"❌ An error occurred: {str(e)}")
            await page.screenshot(path="error_screenshot.png")
            print("📸 Error screenshot saved as error_screenshot.png")
            
        finally:
            print("🏁 Closing browser...")
            await browser.close()

if __name__ == "__main__":
    print("🚀 Starting iPhone 16 Pro search automation...")
    asyncio.run(search_iphone_16_pro())
