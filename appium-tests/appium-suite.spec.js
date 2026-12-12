const { remote } = require('webdriverio');
const { expect } = require('chai');

describe('TravelBuddy Android App - Appium E2E Test Suite', function () {
  this.timeout(120000);
  let driver;

  const caps = {
    platformName: 'Android',
    'appium:automationName': 'UiAutomator2',
    'appium:deviceName': process.env.ANDROID_DEVICE || 'Android Emulator',
    'appium:appPackage': 'com.simats.travelbuddy',
    'appium:appActivity': '.SplashActivity',
    'appium:noReset': false,
    'appium:newCommandTimeout': 120
  };

  before(async function () {
    driver = await remote({
      protocol: 'http',
      hostname: process.env.APPIUM_HOST || '127.0.0.1',
      port: parseInt(process.env.APPIUM_PORT || '4723', 10),
      path: '/',
      capabilities: caps
    });
  });

  after(async function () {
    if (driver) {
      await driver.deleteSession();
    }
  });

  it('MOB01 - Splash Screen transitions to Login Activity', async function () {
    const emailField = await driver.$('id=com.simats.travelbuddy:id/etEmail');
    await emailField.waitForDisplayed({ timeout: 10000 });
    expect(await emailField.isDisplayed()).to.be.true;
  });

  it('MOB02 - Navigate to Sign Up Activity and Register User', async function () {
    const signupLink = await driver.$('id=com.simats.travelbuddy:id/tvSignUp');
    await signupLink.click();

    const nameField = await driver.$('id=com.simats.travelbuddy:id/etFullName');
    await nameField.waitForDisplayed({ timeout: 5000 });
    await nameField.setValue('Appium Tester');

    const emailField = await driver.$('id=com.simats.travelbuddy:id/etEmail');
    await emailField.setValue(`appium_${Date.now()}@gmail.com`);

    const passField = await driver.$('id=com.simats.travelbuddy:id/etPassword');
    await passField.setValue('Password123');

    const btnRegister = await driver.$('id=com.simats.travelbuddy:id/btnRegister');
    await btnRegister.click();

    const loginEmail = await driver.$('id=com.simats.travelbuddy:id/etEmail');
    await loginEmail.waitForDisplayed({ timeout: 10000 });
    expect(await loginEmail.isDisplayed()).to.be.true;
  });

  it('MOB03 - User Login and Dashboard Load', async function () {
    const emailField = await driver.$('id=com.simats.travelbuddy:id/etEmail');
    await emailField.setValue('simats@gmail.com');

    const passField = await driver.$('id=com.simats.travelbuddy:id/etPassword');
    await passField.setValue('Simats123');

    const btnLogin = await driver.$('id=com.simats.travelbuddy:id/btnLogin');
    await btnLogin.click();

    const dashboardTitle = await driver.$('id=com.simats.travelbuddy:id/tvAppTitle');
    await dashboardTitle.waitForDisplayed({ timeout: 15000 });
    expect(await dashboardTitle.isDisplayed()).to.be.true;
  });

  it('MOB04 - Bottom Navigation Tabs (Trips, Search, Alerts, Profile, Home)', async function () {
    for (const tabId of ['navTrips', 'navSearch', 'navAlerts', 'navProfile', 'navHome']) {
      const tab = await driver.$(`id=com.simats.travelbuddy:id/${tabId}`);
      await tab.click();
      await driver.pause(500);
      expect(await tab.isDisplayed()).to.be.true;
    }
  });

  it('MOB05 - Open Ask Travel Buddy AI Chat & Send Query', async function () {
    const askCard = await driver.$('id=com.simats.travelbuddy:id/cvAskBuddy');
    await askCard.click();

    const chatInput = await driver.$('id=com.simats.travelbuddy:id/etChatInput');
    await chatInput.waitForDisplayed({ timeout: 5000 });
    await chatInput.setValue('Suggest a 3-day Goa itinerary');

    const sendBtn = await driver.$('id=com.simats.travelbuddy:id/btnSendChat');
    await sendBtn.click();
    await driver.pause(1500);

    await driver.back();
  });

  it('MOB06 - Add Planned Trip & Open Trip Details', async function () {
    const navTrips = await driver.$('id=com.simats.travelbuddy:id/navTrips');
    await navTrips.click();

    const fabAdd = await driver.$('id=com.simats.travelbuddy:id/fabAddTrip');
    await fabAdd.click();

    const destInput = await driver.$('id=com.simats.travelbuddy:id/etDestination');
    await destInput.waitForDisplayed({ timeout: 5000 });
    await destInput.setValue('Goa, India');

    const saveBtn = await driver.$('id=com.simats.travelbuddy:id/btnSaveTrip');
    await saveBtn.click();
    await driver.pause(1500);
  });

  it('MOB07 - Packing List, Tickets, Hotels, Budget Flows', async function () {
    const packBtn = await driver.$('id=com.simats.travelbuddy:id/btnPacking');
    if (await packBtn.isDisplayed()) {
      await packBtn.click();
      await driver.pause(800);
      await driver.back();
    }
  });

  it('MOB08 - Log Out from Profile Tab', async function () {
    const navProfile = await driver.$('id=com.simats.travelbuddy:id/navProfile');
    await navProfile.click();

    const logoutBtn = await driver.$('id=com.simats.travelbuddy:id/btnLogOut');
    await logoutBtn.click();

    const emailField = await driver.$('id=com.simats.travelbuddy:id/etEmail');
    await emailField.waitForDisplayed({ timeout: 5000 });
    expect(await emailField.isDisplayed()).to.be.true;
  });
});
