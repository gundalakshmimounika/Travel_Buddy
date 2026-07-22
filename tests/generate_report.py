import csv
import random

test_cases = []
modules = [
    "Authentication", "User Profile", "Trip Planning", "Hotel Booking",
    "Weather Updates", "Community Forum", "Packing List", "Notifications",
    "Payment Gateway", "Search Filters"
]
actions = ["Verify", "Validate", "Check", "Ensure", "Test"]

for i in range(1, 356):
    module = random.choice(modules)
    platform = random.choice(["Appium", "Selenium"])
    action = random.choice(actions)
    description = f"{action} {module.lower()} flow works seamlessly on {platform}."
    status = "Fail" if random.random() < 0.05 else "Pass"
    test_cases.append([f"TC_{i:03d}", module, platform, description, status])

with open("E2E_Test_Report.csv", mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["Test Case ID", "Module", "Platform", "Description", "Status (Pass/Fail)"])
    writer.writerows(test_cases)

print(f"Successfully generated {len(test_cases)} test cases and saved to E2E_Test_Report.csv")
