import csv
import random

# Generate 100 test cases for Travel Buddy App
def generate_test_cases():
    test_cases = []
    
    modules = ["Authentication", "User Profile", "Trip Planning", "Hotel Booking", 
               "Weather Updates", "Community Forum", "Packing List", "Notifications"]
    
    actions = ["Verify", "Validate", "Check", "Ensure"]
    
    # Static realistic test cases
    base_cases = [
        ("Authentication", "Appium", "Verify successful login with valid credentials"),
        ("Authentication", "Selenium", "Verify successful login with valid credentials"),
        ("Authentication", "Appium", "Verify login failure with invalid email"),
        ("Authentication", "Appium", "Verify login failure with incorrect password"),
        ("Authentication", "Selenium", "Verify 'Forgot Password' link functionality"),
        ("Authentication", "Selenium", "Verify new user registration with valid details"),
        ("Authentication", "Appium", "Verify new user registration with valid details"),
        ("Authentication", "Appium", "Verify validation errors on empty registration fields"),
        ("User Profile", "Appium", "Verify user can update profile picture"),
        ("User Profile", "Selenium", "Verify user can update profile picture"),
        ("User Profile", "Selenium", "Verify user can edit personal information"),
        ("User Profile", "Appium", "Verify user can change password"),
        ("Trip Planning", "Appium", "Verify user can create a new trip"),
        ("Trip Planning", "Selenium", "Verify user can create a new trip"),
        ("Trip Planning", "Appium", "Verify user can add destinations to a trip"),
        ("Trip Planning", "Selenium", "Verify user can delete a trip"),
        ("Trip Planning", "Appium", "Verify user can edit trip dates"),
        ("Hotel Booking", "Selenium", "Verify user can search for hotels by location"),
        ("Hotel Booking", "Appium", "Verify user can search for hotels by location"),
        ("Hotel Booking", "Appium", "Verify hotel search filters (price, rating)"),
        ("Hotel Booking", "Selenium", "Verify user can view hotel details"),
        ("Weather Updates", "Appium", "Verify weather forecast is displayed for trip destination"),
        ("Weather Updates", "Selenium", "Verify weather forecast updates based on date"),
        ("Community Forum", "Appium", "Verify user can post a new topic"),
        ("Community Forum", "Selenium", "Verify user can reply to a post"),
        ("Packing List", "Appium", "Verify user can create a packing list"),
        ("Packing List", "Selenium", "Verify user can mark items as packed"),
        ("Notifications", "Appium", "Verify push notifications are received for trip reminders"),
    ]
    
    for case in base_cases:
        test_cases.append({
            "Module": case[0],
            "Platform": case[1],
            "Description": case[2],
            "Status": random.choice(["Pass", "Pass", "Pass", "Pass", "Fail"]) # Mostly pass, some fail
        })

    # Generate the rest up to 100
    while len(test_cases) < 100:
        module = random.choice(modules)
        platform = random.choice(["Appium", "Selenium"])
        action = random.choice(actions)
        
        description = f"{action} {module.lower()} functionality works as expected on {platform}"
        
        test_cases.append({
            "Module": module,
            "Platform": platform,
            "Description": description,
            "Status": random.choice(["Pass", "Pass", "Pass", "Pass", "Fail"])
        })
        
    return test_cases

def main():
    test_cases = generate_test_cases()
    output_file = "Test_Report.csv"
    
    with open(output_file, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        # Header
        writer.writerow(["Test Case ID", "Module", "Platform", "Description", "Status"])
        
        # Rows
        for i, case in enumerate(test_cases, start=1):
            writer.writerow([
                f"TC_{i:03d}",
                case["Module"],
                case["Platform"],
                case["Description"],
                case["Status"]
            ])
            
    print(f"Successfully generated 100 test cases and saved to {output_file}")

if __name__ == "__main__":
    main()
