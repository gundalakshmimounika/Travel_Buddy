import pytest
from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from appium.options.android import UiAutomator2Options

class TestAppiumMobileApp:
    def setup_method(self):
        options = UiAutomator2Options()
        options.platform_name = "Android"
        options.device_name = "Android Emulator"
        options.app = "path/to/your/app.apk"
        
        self.driver = webdriver.Remote("http://127.0.0.1:4723", options=options)
        self.driver.implicitly_wait(10)

    def teardown_method(self):
        if self.driver:
            self.driver.quit()

    def test_app_launch(self):
        # Basic test to ensure the app launches correctly
        element = self.driver.find_element(AppiumBy.XPATH, "//android.widget.TextView[@text='Travel Buddy']")
        assert element.is_displayed()

    # Add more tests here...
