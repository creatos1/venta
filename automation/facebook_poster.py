"""
Facebook Marketplace automation module
Handles automated posting to Facebook using Selenium
"""

import os
import time
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import json

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
    SELENIUM_AVAILABLE = True
except ImportError:
    print("Selenium not installed. Facebook automation will not be available.")
    webdriver = None
    By = None
    WebDriverWait = None
    EC = None
    Options = None
    Service = None
    TimeoutException = None
    NoSuchElementException = None
    SELENIUM_AVAILABLE = False

from models import Product, PostingSchedule

class FacebookPoster:
    """Handles automated posting to Facebook Marketplace"""
    
    def __init__(self, db_manager, api_config):
        self.db_manager = db_manager
        self.api_config = api_config
        self.logger = logging.getLogger(__name__)
        self.driver = None
        self.is_logged_in = False
        
    def initialize_driver(self):
        """Initialize Chrome WebDriver with appropriate options"""
        if not SELENIUM_AVAILABLE or not webdriver:
            raise Exception("Selenium WebDriver not available")
        
        try:
            chrome_options = Options()
            
            # Basic options for automation
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # User agent to avoid detection
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            
            # Profile directory for persistent login
            profile_dir = os.path.join(os.getcwd(), "chrome_profile")
            chrome_options.add_argument(f"--user-data-dir={profile_dir}")
            
            # Window size
            chrome_options.add_argument("--window-size=1366,768")
            
            # Initialize driver
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            self.logger.info("Chrome WebDriver initialized successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize Chrome WebDriver: {e}")
            return False
    
    def login_to_facebook(self, email: str = None, password: str = None):
        """Login to Facebook (will prompt for credentials if not provided)"""
        if not self.driver:
            if not self.initialize_driver():
                return False
        
        try:
            # Go to Facebook
            self.driver.get("https://www.facebook.com")
            time.sleep(3)
            
            # Check if already logged in
            if self.check_login_status():
                self.is_logged_in = True
                return True
            
            # If credentials provided, attempt automatic login
            if email and password:
                try:
                    email_input = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.ID, "email"))
                    )
                    password_input = self.driver.find_element(By.ID, "pass")
                    login_button = self.driver.find_element(By.NAME, "login")
                    
                    email_input.send_keys(email)
                    password_input.send_keys(password)
                    login_button.click()
                    
                    time.sleep(5)
                    
                    if self.check_login_status():
                        self.is_logged_in = True
                        self.logger.info("Successfully logged into Facebook")
                        return True
                    else:
                        self.logger.warning("Facebook login failed - manual intervention may be required")
                        
                except Exception as e:
                    self.logger.error(f"Error during Facebook login: {e}")
            
            # Manual login message
            self.logger.info("Please login to Facebook manually. Waiting for login completion...")
            
            # Wait for manual login (check every 5 seconds for up to 5 minutes)
            for _ in range(60):  # 5 minutes
                time.sleep(5)
                if self.check_login_status():
                    self.is_logged_in = True
                    self.logger.info("Facebook login detected")
                    return True
            
            self.logger.error("Facebook login timeout - please try again")
            return False
            
        except Exception as e:
            self.logger.error(f"Error during Facebook login process: {e}")
            return False
    
    def check_login_status(self):
        """Check if user is logged into Facebook"""
        try:
            # Look for elements that indicate successful login
            current_url = self.driver.current_url
            if "facebook.com" not in current_url:
                return False
            
            # Check for profile or home page elements
            try:
                # Look for navigation bar or profile elements
                WebDriverWait(self.driver, 5).until(
                    lambda driver: any([
                        driver.find_elements(By.CSS_SELECTOR, "[aria-label*='Profile']"),
                        driver.find_elements(By.CSS_SELECTOR, "[data-testid='blue_bar_profile_link']"),
                        driver.find_elements(By.CSS_SELECTOR, "[role='navigation']"),
                        "facebook.com/login" not in driver.current_url
                    ])
                )
                return True
            except TimeoutException:
                return False
                
        except Exception as e:
            self.logger.error(f"Error checking Facebook login status: {e}")
            return False
    
    def navigate_to_marketplace(self):
        """Navigate to Facebook Marketplace"""
        if not self.is_logged_in:
            self.logger.error("Not logged into Facebook")
            return False
        
        try:
            # Go to Facebook Marketplace
            self.driver.get("https://www.facebook.com/marketplace")
            time.sleep(3)
            
            # Wait for marketplace to load
            WebDriverWait(self.driver, 10).until(
                lambda driver: "marketplace" in driver.current_url.lower()
            )
            
            self.logger.info("Successfully navigated to Facebook Marketplace")
            return True
            
        except Exception as e:
            self.logger.error(f"Error navigating to Facebook Marketplace: {e}")
            return False
    
    def create_marketplace_listing(self, product: Product, message_template: str = "") -> bool:
        """Create a new listing on Facebook Marketplace"""
        if not self.navigate_to_marketplace():
            return False
        
        try:
            # Look for "Create new listing" or "Sell" button
            sell_buttons = [
                (By.CSS_SELECTOR, "[aria-label*='Create new listing']"),
                (By.CSS_SELECTOR, "[aria-label*='Sell']"),
                (By.XPATH, "//span[contains(text(), 'Create new listing')]"),
                (By.XPATH, "//span[contains(text(), 'Sell')]"),
                (By.CSS_SELECTOR, "[data-testid*='sell']"),
            ]
            
            sell_button = None
            for selector_type, selector in sell_buttons:
                try:
                    sell_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((selector_type, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not sell_button:
                self.logger.error("Could not find 'Create listing' button")
                return False
            
            sell_button.click()
            time.sleep(3)
            
            # Wait for listing form to appear
            time.sleep(2)
            
            # Fill in product information
            success = self.fill_listing_form(product, message_template)
            
            if success:
                self.logger.info(f"Successfully created Facebook Marketplace listing for {product.name}")
            else:
                self.logger.error(f"Failed to create Facebook Marketplace listing for {product.name}")
            
            return success
            
        except Exception as e:
            self.logger.error(f"Error creating Facebook Marketplace listing: {e}")
            return False
    
    def fill_listing_form(self, product: Product, message_template: str = "") -> bool:
        """Fill the Facebook Marketplace listing form"""
        try:
            # Wait for form to load
            time.sleep(3)
            
            # Title field
            title_selectors = [
                (By.CSS_SELECTOR, "input[placeholder*='title']"),
                (By.CSS_SELECTOR, "input[placeholder*='What are you selling']"),
                (By.CSS_SELECTOR, "[aria-label*='Title']"),
                (By.XPATH, "//input[@type='text'][1]")
            ]
            
            title_field = None
            for selector_type, selector in title_selectors:
                try:
                    title_field = WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((selector_type, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if title_field:
                title_field.clear()
                title_field.send_keys(product.name)
                time.sleep(1)
            else:
                self.logger.warning("Could not find title field")
            
            # Price field
            price_selectors = [
                (By.CSS_SELECTOR, "input[placeholder*='price']"),
                (By.CSS_SELECTOR, "input[placeholder*='Price']"),
                (By.CSS_SELECTOR, "input[type='number']"),
                (By.XPATH, "//input[@placeholder='$']")
            ]
            
            price_field = None
            for selector_type, selector in price_selectors:
                try:
                    price_field = self.driver.find_element(selector_type, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if price_field:
                price_field.clear()
                price_field.send_keys(str(int(product.price)))
                time.sleep(1)
            else:
                self.logger.warning("Could not find price field")
            
            # Description field
            description_text = message_template.format(
                product_name=product.name,
                price=product.price,
                description=product.description,
                category=product.category
            ) if message_template else product.description
            
            description_selectors = [
                (By.CSS_SELECTOR, "textarea[placeholder*='description']"),
                (By.CSS_SELECTOR, "textarea[placeholder*='Describe']"),
                (By.CSS_SELECTOR, "[aria-label*='Description']"),
                (By.CSS_SELECTOR, "textarea")
            ]
            
            description_field = None
            for selector_type, selector in description_selectors:
                try:
                    description_field = self.driver.find_element(selector_type, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if description_field:
                description_field.clear()
                description_field.send_keys(description_text)
                time.sleep(1)
            else:
                self.logger.warning("Could not find description field")
            
            # Category selection (attempt to set category)
            if product.category:
                try:
                    self.select_category(product.category)
                except Exception as e:
                    self.logger.warning(f"Could not set category: {e}")
            
            # Upload image if available
            if product.image_url and os.path.exists(product.image_url):
                try:
                    self.upload_product_image(product.image_url)
                except Exception as e:
                    self.logger.warning(f"Could not upload image: {e}")
            
            # Submit the listing
            return self.submit_listing()
            
        except Exception as e:
            self.logger.error(f"Error filling listing form: {e}")
            return False
    
    def select_category(self, category: str):
        """Select product category"""
        try:
            # Look for category dropdown or selection
            category_selectors = [
                (By.CSS_SELECTOR, "[aria-label*='Category']"),
                (By.CSS_SELECTOR, "[placeholder*='category']"),
                (By.XPATH, "//span[contains(text(), 'Category')]")
            ]
            
            for selector_type, selector in category_selectors:
                try:
                    category_element = self.driver.find_element(selector_type, selector)
                    category_element.click()
                    time.sleep(1)
                    
                    # Try to find matching category option
                    category_options = self.driver.find_elements(By.XPATH, f"//span[contains(text(), '{category}')]")
                    if category_options:
                        category_options[0].click()
                        time.sleep(1)
                        break
                        
                except NoSuchElementException:
                    continue
                    
        except Exception as e:
            self.logger.warning(f"Error selecting category: {e}")
    
    def upload_product_image(self, image_path: str):
        """Upload product image"""
        try:
            # Look for file input or upload button
            upload_selectors = [
                (By.CSS_SELECTOR, "input[type='file']"),
                (By.CSS_SELECTOR, "[aria-label*='Add photo']"),
                (By.XPATH, "//input[@type='file']")
            ]
            
            file_input = None
            for selector_type, selector in upload_selectors:
                try:
                    file_input = self.driver.find_element(selector_type, selector)
                    break
                except NoSuchElementException:
                    continue
            
            if file_input:
                file_input.send_keys(os.path.abspath(image_path))
                time.sleep(3)  # Wait for upload to complete
                self.logger.info("Image uploaded successfully")
            else:
                self.logger.warning("Could not find file upload input")
                
        except Exception as e:
            self.logger.error(f"Error uploading image: {e}")
    
    def submit_listing(self) -> bool:
        """Submit the marketplace listing"""
        try:
            # Look for submit/publish button
            submit_selectors = [
                (By.CSS_SELECTOR, "[aria-label*='Publish']"),
                (By.CSS_SELECTOR, "[aria-label*='Post']"),
                (By.XPATH, "//span[contains(text(), 'Publish')]"),
                (By.XPATH, "//span[contains(text(), 'Post')]"),
                (By.XPATH, "//span[contains(text(), 'List item')]")
            ]
            
            submit_button = None
            for selector_type, selector in submit_selectors:
                try:
                    submit_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((selector_type, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if submit_button:
                submit_button.click()
                time.sleep(5)  # Wait for submission to complete
                
                # Check for success indicators
                success_indicators = [
                    "Your listing is now live",
                    "Posted successfully",
                    "Listing created",
                    "marketplace"
                ]
                
                page_content = self.driver.page_source.lower()
                for indicator in success_indicators:
                    if indicator.lower() in page_content:
                        return True
                
                # If no success indicator found, assume success if no error
                return True
                
            else:
                self.logger.error("Could not find submit button")
                return False
                
        except Exception as e:
            self.logger.error(f"Error submitting listing: {e}")
            return False
    
    def post_product(self, product: Product, message_template: str = "") -> bool:
        """Post a single product to Facebook Marketplace"""
        try:
            if not self.is_logged_in:
                # Try to login with stored credentials or prompt
                fb_email = os.getenv("FACEBOOK_EMAIL")
                fb_password = os.getenv("FACEBOOK_PASSWORD")
                
                if not self.login_to_facebook(fb_email, fb_password):
                    return False
            
            return self.create_marketplace_listing(product, message_template)
            
        except Exception as e:
            self.logger.error(f"Error posting product to Facebook: {e}")
            return False
    
    def post_scheduled_products(self):
        """Post all scheduled products for Facebook"""
        try:
            # Get pending Facebook posts
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT ps.*, p.* FROM posting_schedules ps
                    JOIN products p ON ps.product_id = p.id
                    WHERE ps.platform = 'facebook' 
                    AND ps.status = 'pending' 
                    AND ps.scheduled_time <= datetime('now')
                ''')
                
                scheduled_posts = cursor.fetchall()
            
            if not scheduled_posts:
                self.logger.info("No Facebook posts scheduled")
                return True
            
            success_count = 0
            
            for post_row in scheduled_posts:
                try:
                    # Create product object
                    product = Product(
                        id=post_row['id'],
                        name=post_row['name'],
                        description=post_row['description'],
                        price=post_row['price'],
                        cost=post_row['cost'],
                        stock=post_row['stock'],
                        category=post_row['category'],
                        image_url=post_row['image_url'],
                        active=post_row['active']
                    )
                    
                    # Get message template
                    template = post_row['message_template'] or ""
                    
                    # Attempt to post
                    if self.post_product(product, template):
                        # Update schedule status
                        with self.db_manager.get_connection() as conn:
                            cursor = conn.cursor()
                            cursor.execute('''
                                UPDATE posting_schedules 
                                SET status='posted', last_posted=datetime('now')
                                WHERE id=?
                            ''', (post_row['id'],))
                            conn.commit()
                        
                        success_count += 1
                        self.logger.info(f"Successfully posted {product.name} to Facebook")
                        
                        # Wait between posts to avoid rate limiting
                        time.sleep(10)
                    else:
                        # Update schedule status to failed
                        with self.db_manager.get_connection() as conn:
                            cursor = conn.cursor()
                            cursor.execute('''
                                UPDATE posting_schedules 
                                SET status='failed'
                                WHERE id=?
                            ''', (post_row['id'],))
                            conn.commit()
                        
                        self.logger.error(f"Failed to post {product.name} to Facebook")
                
                except Exception as e:
                    self.logger.error(f"Error processing scheduled post: {e}")
                    continue
            
            self.logger.info(f"Completed Facebook posting: {success_count}/{len(scheduled_posts)} successful")
            return success_count > 0
            
        except Exception as e:
            self.logger.error(f"Error posting scheduled Facebook products: {e}")
            return False
    
    def close(self):
        """Close the browser driver"""
        try:
            if self.driver:
                self.driver.quit()
                self.driver = None
                self.is_logged_in = False
                self.logger.info("Facebook poster driver closed")
        except Exception as e:
            self.logger.error(f"Error closing Facebook poster driver: {e}")
    
    def __del__(self):
        """Destructor to ensure driver is closed"""
        self.close()
