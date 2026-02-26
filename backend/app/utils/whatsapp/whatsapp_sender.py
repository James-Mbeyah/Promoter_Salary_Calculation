import time
import logging
import urllib.parse
import os
import random
import re

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


WHATSAPP_WEB_URL = "https://web.whatsapp.com"


class WhatsAppSender:

    def __init__(self, driver_path: str):
        self.driver_path = driver_path
        self.driver = None

        logging.basicConfig(
            filename="whatsapp_logs.log",
            level=logging.INFO,
            format="%(asctime)s - %(levelname)s - %(message)s"
        )

    def normalize_phone(self, phone: str) -> str:
        """Convert to clean international format without + (e.g. 254739285561)"""
        digits = re.sub(r'\D', '', str(phone).strip())

        if digits.startswith('0') and len(digits) > 9:
            digits = digits[1:]
        elif len(digits) == 9 and digits.startswith(('7', '1')):
            digits = '254' + digits

        if not (10 <= len(digits) <= 15) or not digits.isdigit():
            raise ValueError(f"Invalid phone number after normalization: {phone} → {digits}")

        return digits

    def type_like_human(self, element, text: str):
        """Type character by character with variable speed"""
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.04, 0.13))

    def start(self):
        """Launch Chrome with persistent WhatsApp session"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--remote-debugging-port=9222")
            chrome_options.add_argument("--start-maximized")

            session_path = os.path.abspath("whatsapp_session")
            chrome_options.add_argument(f"--user-data-dir={session_path}")

            print("Launching ChromeDriver...")
            service = Service(executable_path=self.driver_path)
            self.driver = webdriver.Chrome(service=service, options=chrome_options)

            print("Opening WhatsApp Web...")
            self.driver.get(WHATSAPP_WEB_URL)

            print("Waiting for WhatsApp login (scan QR if needed)...")
            WebDriverWait(self.driver, 150).until(
                EC.presence_of_element_located((By.ID, "side"))
            )

            print("Login successful. Stabilizing UI...")

            try:
                WebDriverWait(self.driver, 30).until(
                    EC.invisibility_of_element_located(
                        (By.CSS_SELECTOR, 'div[role="dialog"], div[role="alertdialog"]')
                    )
                )
            except:
                pass

            print("WhatsApp ready.")

        except Exception as e:
            logging.error(f"Start failed: {str(e)}")
            print(f"ERROR starting WhatsApp: {e}")
            raise

    def _handle_possible_dialog(self):
        """Close blocking popups if present"""
        try:
            dialog = WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.XPATH, '//div[@role="dialog"]'))
            )

            print("Dialog detected — closing...")

            buttons = dialog.find_elements(By.XPATH, ".//button")
            if buttons:
                buttons[0].click()
                time.sleep(2)

        except TimeoutException:
            pass
        except Exception as e:
            logging.warning(f"Dialog handling failed: {str(e)}")

    def send_message(self, phone: str, message: str):
        try:
            if not self.driver:
                raise Exception("Driver not started")

            phone = self.normalize_phone(phone)
            print(f"Sending message to {phone}...")

            encoded_message = urllib.parse.quote(message)
            url = (
                f"https://web.whatsapp.com/send?"
                f"phone={phone}&text={encoded_message}"
            )

            self.driver.get(url)

            try:
                WebDriverWait(self.driver, 45).until(
                    EC.presence_of_element_located((By.XPATH, "//header"))
                )
            except TimeoutException:
                print(f"Timed out waiting for chat to load for {phone}")
                return

            time.sleep(3)

            self._handle_possible_dialog()

            try:
                message_box = WebDriverWait(self.driver, 45).until(
                    EC.element_to_be_clickable(
                        (By.XPATH, '//footer//div[@contenteditable="true"]')
                    )
                )
            except TimeoutException:
                print(f"Message box not found for {phone} — skipping")
                logging.error(f"Message box not found for {phone}")
                return

            message_box.click()
            time.sleep(1.5)

          
            send_button = None
            selectors = [
                '//span[@data-icon="send"]/ancestor::button',
                '//span[@data-testid="send"]/ancestor::button',
                '//button[@aria-label="Send"]'
            ]

            for selector in selectors:
                try:
                    send_button = WebDriverWait(self.driver, 8).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    break
                except:
                    continue

            if send_button:
                try:
                    send_button.click()
                except:
                    self.driver.execute_script("arguments[0].click();", send_button)
                print(f"Message sent to {phone} via button")
                logging.info(f"Message sent to {phone}")
            else:
                print("Send button not found — using ENTER fallback")
                actions = ActionChains(self.driver)
                actions.move_to_element(message_box).click().send_keys(Keys.ENTER).perform()
                logging.info(f"Message sent to {phone} via ENTER fallback")

            time.sleep(4 + random.uniform(2, 5))

        except Exception as e:
            logging.error(f"Failed to send to {phone} - {str(e)}")
            print(f"Failed to send to {phone}: {e}")

    def close(self):
        if self.driver:
            print("Closing browser...")
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None
            print("Browser closed.")