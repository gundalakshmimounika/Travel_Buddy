import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By

class TestSeleniumWebApp:
    def setup_method(self):
        # Using Chrome for the frontend tests
        self.driver = webdriver.Chrome()
        self.driver.implicitly_wait(10)
        self.driver.maximize_window()

    def teardown_method(self):
        if self.driver:
            self.driver.quit()

    def test_homepage_title(self):
        # Open the index.html or local development server
        # self.driver.get("http://localhost/travel-buddy/frontend/index.html")
        self.driver.get("http://localhost:8000") # Adjust port as needed
        assert "Travel" in self.driver.title or "Buddy" in self.driver.title

    # Add more web end-to-end tests here...
