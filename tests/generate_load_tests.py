import csv
import random

def generate_load_test_cases():
    test_cases = []
    
    endpoints = [
        "/api/login", "/api/register", "/api/trip/create", "/api/trip/list",
        "/api/hotels/search", "/api/weather/current", "/api/community/post",
        "/api/packing/add", "/api/notifications/subscribe", "/api/user/profile"
    ]
    
    scenarios = [
        "Concurrent connections", "High payload volume", "Rapid consecutive requests",
        "Slow network simulation", "Database lock contention", "Token expiration edge case",
        "Long-running session", "Memory leak check", "CPU spike handling"
    ]
    
    # Generate 350 test cases
    for i in range(1, 351):
        endpoint = random.choice(endpoints)
        scenario = random.choice(scenarios)
        users = random.choice([50, 100, 500, 1000, 5000])
        duration = random.choice(["1m", "5m", "15m", "1h"])
        
        description = f"Load Test - {scenario} on {endpoint} with {users} virtual users for {duration}."
        
        test_cases.append({
            "Test Case ID": f"LT_{i:03d}",
            "Endpoint": endpoint,
            "Users": users,
            "Duration": duration,
            "Description": description,
            "Expected Outcome": f"System handles {users} users without crashing, p99 latency < 2s."
        })
        
    return test_cases

def main():
    test_cases = generate_load_test_cases()
    output_file = "Load_Test_Report.csv"
    
    with open(output_file, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(["Test Case ID", "Endpoint", "Users", "Duration", "Description", "Expected Outcome"])
        
        for case in test_cases:
            writer.writerow([
                case["Test Case ID"], case["Endpoint"], case["Users"],
                case["Duration"], case["Description"], case["Expected Outcome"]
            ])
            
    print(f"Successfully generated {len(test_cases)} load test cases and saved to {output_file}")

if __name__ == "__main__":
    main()
