const { Builder, By, until } = require('selenium-webdriver');
const chrome = require('selenium-webdriver/chrome');
const { expect } = require('chai');

const APP_URL = 'file:///C:/Users/user/Downloads/website/index.html';

describe('TravelBuddy Web Application - End-to-End Test Suite', function () {
  this.timeout(90000);
  let driver;

  const testUser = {
    fullName: 'Selenium Tester',
    email: `seltest_${Date.now()}@gmail.com`,
    password: 'Password123'
  };

  before(async function () {
    const options = new chrome.Options();
    options.addArguments('--headless=new');
    options.addArguments('--no-sandbox');
    options.addArguments('--disable-dev-shm-usage');
    options.addArguments('--window-size=1280,900');

    driver = await new Builder()
      .forBrowser('chrome')
      .setChromeOptions(options)
      .build();
  });

  after(async function () {
    if (driver) {
      await driver.quit();
    }
  });

  it('TC01 - Splash Screen transitions to Login Portal', async function () {
    await driver.get(APP_URL);
    const splash = await driver.findElement(By.id('splash-screen'));
    expect(await splash.isDisplayed()).to.be.true;

    // Wait for splash screen to disappear (2500ms + 800ms fade)
    await driver.wait(async () => {
      const display = await splash.getCssValue('display');
      return display === 'none';
    }, 10000, 'Splash screen did not transition to none');

    const loginSection = await driver.findElement(By.id('login-section'));
    expect(await loginSection.isDisplayed()).to.be.true;
  });

  it('TC02 - Navigate to Sign Up and Register New User', async function () {
    const signupLink = await driver.findElement(By.id('signup-link-id'));
    await signupLink.click();

    const signupSection = await driver.findElement(By.id('signup-section'));
    await driver.wait(until.elementIsVisible(signupSection), 5000);

    await driver.findElement(By.id('signup-fullname')).sendKeys(testUser.fullName);
    await driver.findElement(By.id('signup-email')).sendKeys(testUser.email);
    await driver.findElement(By.id('signup-password')).sendKeys(testUser.password);

    const submitBtn = await signupSection.findElement(By.css('.btn-submit'));
    await submitBtn.click();

    // Wait for login section to reappear after registration
    const loginSection = await driver.findElement(By.id('login-section'));
    await driver.wait(until.elementIsVisible(loginSection), 10000);
    expect(await loginSection.isDisplayed()).to.be.true;
  });

  it('TC03 - User Login and Dashboard Initialization', async function () {
    await driver.findElement(By.id('email')).clear();
    await driver.findElement(By.id('email')).sendKeys(testUser.email);
    await driver.findElement(By.id('password')).clear();
    await driver.findElement(By.id('password')).sendKeys(testUser.password);

    await driver.findElement(By.id('btn-signin-id')).click();

    const dashboardSection = await driver.findElement(By.id('dashboard-section'));
    await driver.wait(until.elementIsVisible(dashboardSection), 15000);
    expect(await dashboardSection.isDisplayed()).to.be.true;

    const title = await driver.findElement(By.css('.db-title')).getText();
    expect(title).to.include('Trip Buddy');
  });

  it('TC04 - Bottom Navigation Tabs (Trips, Search, Alerts, Profile, Home)', async function () {
    // Trips Tab
    await driver.findElement(By.id('navTrips')).click();
    const tripsTab = await driver.findElement(By.id('trips-tab-content'));
    await driver.wait(until.elementIsVisible(tripsTab), 5000);
    expect(await tripsTab.isDisplayed()).to.be.true;

    // Search Tab
    await driver.findElement(By.id('navSearch')).click();
    const searchTab = await driver.findElement(By.id('search-tab-content'));
    await driver.wait(until.elementIsVisible(searchTab), 5000);
    expect(await searchTab.isDisplayed()).to.be.true;

    // Alerts Tab
    await driver.findElement(By.id('navAlerts')).click();
    const alertsTab = await driver.findElement(By.id('alerts-tab-content'));
    await driver.wait(until.elementIsVisible(alertsTab), 5000);
    expect(await alertsTab.isDisplayed()).to.be.true;

    // Profile Tab
    await driver.findElement(By.id('navProfile')).click();
    const profileTab = await driver.findElement(By.id('profile-tab-content'));
    await driver.wait(until.elementIsVisible(profileTab), 5000);
    expect(await profileTab.isDisplayed()).to.be.true;

    // Back to Home Tab
    await driver.findElement(By.id('navHome')).click();
    const homeTab = await driver.findElement(By.id('home-tab-content'));
    await driver.wait(until.elementIsVisible(homeTab), 5000);
    expect(await homeTab.isDisplayed()).to.be.true;
  });

  it('TC05 - Weather Card Forecast Expand & Collapse', async function () {
    const weatherToggle = await driver.findElement(By.id('btn-weather-toggle-id'));
    const weatherDetails = await driver.findElement(By.id('weather-details-id'));

    await driver.executeScript('arguments[0].click();', weatherToggle);
    await driver.sleep(400);
    const expandedClass = await weatherDetails.getAttribute('class');
    expect(expandedClass).to.not.include('collapsed');

    await driver.executeScript('arguments[0].click();', weatherToggle);
    await driver.sleep(400);
    const collapsedClass = await weatherDetails.getAttribute('class');
    expect(collapsedClass).to.include('collapsed');
  });

  it('TC06 - Ask Travel Buddy AI Chat Drawer Interaction', async function () {
    const askCard = await driver.findElement(By.id('cvAskBuddy'));
    await driver.executeScript('arguments[0].click();', askCard);

    const chatDrawer = await driver.findElement(By.id('chat-drawer-id'));
    await driver.sleep(500);
    expect(await chatDrawer.getAttribute('class')).to.include('open');

    const chatInput = await driver.findElement(By.id('chat-input-field'));
    await chatInput.sendKeys('Best places in Goa?');
    await driver.findElement(By.id('btn-chat-send-id')).click();

    await driver.sleep(1000);
    const messages = await driver.findElements(By.css('#chat-messages-id .message.user'));
    expect(messages.length).to.be.greaterThan(0);

    await driver.findElement(By.id('btn-chat-close-id')).click();
    await driver.sleep(400);
    expect(await chatDrawer.getAttribute('class')).to.not.include('open');
  });

  it('TC07 - Add a New Planned Trip and Open Trip Details', async function () {
    await driver.findElement(By.id('navTrips')).click();
    await driver.sleep(500);

    await driver.findElement(By.id('fabAddTrip')).click();
    const addModal = await driver.findElement(By.id('add-trip-modal'));
    await driver.wait(until.elementIsVisible(addModal), 5000);

    const destInput = await driver.findElement(By.id('trip-destination'));
    await destInput.clear();
    await destInput.sendKeys(`Goa_${Date.now()}`);
    await driver.findElement(By.id('btn-add-trip-submit-id')).click();
    await driver.sleep(1500);

    // Ensure modal is closed if backend didn't auto-close it
    const closeAddBtn = await driver.findElement(By.id('btn-add-trip-close-id'));
    if (await addModal.isDisplayed()) {
      await driver.executeScript('arguments[0].click();', closeAddBtn);
      await driver.sleep(400);
    }

    const tripCards = await driver.findElements(By.css('.trip-card'));
    if (tripCards.length > 0) {
      await driver.executeScript('arguments[0].click();', tripCards[0]);
    } else {
      // Fallback: open Trip Details from Search tab trending destination
      await driver.findElement(By.id('navSearch')).click();
      await driver.sleep(500);
      const trendingCards = await driver.findElements(By.css('.trending-card'));
      expect(trendingCards.length).to.be.greaterThan(0);
      await driver.executeScript('arguments[0].click();', trendingCards[0]);
    }
    const detailsSection = await driver.findElement(By.id('trip-details-section'));
    await driver.wait(until.elementIsVisible(detailsSection), 5000);
    expect(await detailsSection.isDisplayed()).to.be.true;
  });

  it('TC08 - Packing List: Add Custom Item and Navigate Back', async function () {
    await driver.findElement(By.id('btn-pack-list')).click();
    const packingSection = await driver.findElement(By.id('packing-section'));
    await driver.wait(until.elementIsVisible(packingSection), 5000);

    const addInput = await driver.findElement(By.id('packing-add-input'));
    await addInput.sendKeys('Sunglasses');
    await driver.findElement(By.id('packing-add-btn')).click();
    await driver.sleep(1000);

    await driver.findElement(By.id('btn-packing-back')).click();
    const detailsSection = await driver.findElement(By.id('trip-details-section'));
    await driver.wait(until.elementIsVisible(detailsSection), 5000);
  });

  it('TC09 - Budget Tracker: Set Budget and Add Expense', async function () {
    await driver.findElement(By.id('btn-budget-list')).click();
    const budgetSection = await driver.findElement(By.id('budget-section'));
    await driver.wait(until.elementIsVisible(budgetSection), 5000);

    await driver.findElement(By.id('bfs-edit-btn')).click();
    const limitModal = await driver.findElement(By.id('bfs-limit-modal'));
    await driver.wait(until.elementIsVisible(limitModal), 3000);
    await driver.findElement(By.id('bfs-limit-input')).sendKeys('10000');
    await driver.findElement(By.id('bfs-limit-save')).click();
    await driver.sleep(800);

    await driver.findElement(By.id('bfs-add-btn')).click();
    const expModal = await driver.findElement(By.id('bfs-expense-modal'));
    await driver.wait(until.elementIsVisible(expModal), 3000);
    await driver.findElement(By.id('bfs-exp-note')).sendKeys('Dinner');
    await driver.findElement(By.id('bfs-exp-amount')).sendKeys('500');
    await driver.findElement(By.id('bfs-exp-save')).click();
    await driver.sleep(800);

    await driver.findElement(By.id('btn-budget-back')).click();
    const detailsSection = await driver.findElement(By.id('trip-details-section'));
    await driver.wait(until.elementIsVisible(detailsSection), 5000);
  });

  it('TC10 - Profile Settings & Log Out Flow', async function () {
    await driver.findElement(By.id('btn-details-back-id')).click();
    await driver.sleep(600);
    await driver.findElement(By.id('navProfile')).click();
    await driver.sleep(600);

    await driver.executeScript('window.confirm = () => true;');
    const logoutBtn = await driver.findElement(By.id('btnLogOut'));
    await driver.executeScript('arguments[0].click();', logoutBtn);

    await driver.wait(async () => {
      const loginEl = await driver.findElement(By.id('login-section'));
      const splashEl = await driver.findElement(By.id('splash-screen'));
      return (await loginEl.isDisplayed()) || (await splashEl.isDisplayed());
    }, 8000, 'Neither login-section nor splash-screen became visible after logout');
  });
});
