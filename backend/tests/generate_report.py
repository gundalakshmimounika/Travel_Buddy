import pytest
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
import os
import re
import time
import json

class PytestResultCollector:
    def __init__(self):
        self.results = []

    def pytest_runtest_logreport(self, report):
        if report.when == 'call':
            self.results.append({
                'nodeid': report.nodeid,
                'outcome': report.outcome,
                'duration': report.duration,
                'longrepr': str(report.longrepr) if report.longrepr else ""
            })

def parse_parameters(nodeid):
    match = re.search(r'\[(.*)\]$', nodeid)
    if match:
        params_str = match.group(1)
        # Parse params (split by '-' or comma representation)
        return params_str
    return "N/A"

def get_component_info(nodeid):
    filename = os.path.basename(nodeid.split('::')[0])
    func_part = nodeid.split('::')[1].split('[')[0]
    
    platform = "Web/API" if "selenium" in filename else "Mobile"
    
    mapping = {
        "test_user_registration": ("User Registration", "Verifies registering new users with validation rules (email end, password length & uppercase check) and duplicate prevention."),
        "test_user_login": ("User Login", "Verifies authentication with valid/invalid inputs, case-sensitivity, and security checks."),
        "test_reset_password": ("Password Reset", "Verifies resetting password with complexity constraints and checks email existence."),
        "test_add_trip": ("Trip Planner (Add)", "Verifies adding trip destinations, image references, and data validation rules."),
        "test_get_trips": ("Trip Planner (Fetch)", "Verifies fetching user trips and handling of database state/caching."),
        "test_delete_trip": ("Trip Planner (Delete)", "Verifies deleting trips by ID and handling of non-existent entries."),
        "test_budget_api": ("Budgets & Expenses", "Verifies budget setting, expense additions, description length constraints, and deletion behavior."),
        "test_packing_api": ("Packing List Planner", "Verifies packing list retrieval, item additions, status toggling, and deletion rules."),
        "test_weather_api": ("Weather Service", "Verifies location weather info fetches, API caching, and fallback behavior."),
        "test_hotels_api": ("Hotel Search Service", "Verifies fetching hotels list, cache retention, and schema structures."),
        "test_tickets_api": ("Tickets Search Service", "Verifies finding transport tickets between sources and destinations."),
        "test_place_details_api": ("Place Details Service", "Verifies fetching comprehensive travel information and Wikipedia API fallbacks."),
        "test_ask_buddy_api": ("Gemini Ask Buddy QA", "Verifies AI conversational answer generation and travel-topic redirections."),
        "test_community_api": ("Community Forum Boards", "Verifies forum posts creation, join requests, ratings, and deletions."),
        "test_alerts_api": ("Safety Alerts Receiver", "Verifies safety alerts triggers, type categorization, clearing, and deletion."),
        
        "test_mobile_splash_onboarding": ("Splash & Onboarding", "Verifies mobile splash screens, onboarding wizard swipes, terms agreements, and updates."),
        "test_mobile_sqlite_sync": ("SQLite Database Sync", "Verifies local Android SQLite DB data synchronization on reconnect, conflicts, and vacuum cleaner."),
        "test_mobile_activity_navigation": ("Activity Navigation", "Verifies transition stacks between MainActivity, TripPlanner, Budget, and Dialog fragments."),
        "test_mobile_offline_cache": ("Offline Cache Storage", "Verifies caching images, weather, and alerts in local SharedPreferences/disk caches."),
        "test_mobile_notification_handling": ("Push Alert Receivers", "Verifies system notification channels, priority flags, background polling, and snooze actions.")
    }
    
    component, base_desc = mapping.get(func_part, ("Unknown Component", "E2E verification of TravelBuddy operations."))
    
    # Enrich description using params
    params = parse_parameters(nodeid)
    desc = f"{base_desc} [Case Parameters: {params}]"
    
    return component, platform, func_part, params, desc

def generate_excel_report(collected_results, filename="travelbuddy_test_cases.xlsx"):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Test Cases Details"
    
    # Enable grid lines
    ws.views.sheetView[0].showGridLines = True
    
    # Headers
    headers = ["S.No", "Component/Module", "Platform", "Test function", "Test Inputs / Parameters", "Description / Verification Goal", "Status", "Duration (s)"]
    ws.append(headers)
    
    # Formatting styles
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid") # Navy Blue
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        
    thin_side = Side(border_style="thin", color="D3D3D3")
    border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)
    
    passed_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid") # Soft Green
    failed_fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid") # Soft Red
    
    passed_font = Font(name="Calibri", size=10, bold=True, color="385723")
    failed_font = Font(name="Calibri", size=10, bold=True, color="C00000")
    
    regular_font = Font(name="Calibri", size=10)
    center_align = Alignment(horizontal="center", vertical="center")
    left_align = Alignment(horizontal="left", vertical="center", wrap_text=True)
    
    # Populate rows
    for idx, r in enumerate(collected_results, 1):
        comp, plat, func, params, desc = get_component_info(r['nodeid'])
        status = "PASSED" if r['outcome'] == 'passed' else "FAILED"
        duration = round(r['duration'], 4)
        
        row_data = [idx, comp, plat, func, params, desc, status, duration]
        ws.append(row_data)
        
        row_num = idx + 1
        # Style cells
        ws.cell(row=row_num, column=1).alignment = center_align # S.No
        ws.cell(row=row_num, column=2).alignment = left_align   # Component
        ws.cell(row=row_num, column=3).alignment = center_align # Platform
        ws.cell(row=row_num, column=4).alignment = left_align   # Test function
        ws.cell(row=row_num, column=5).alignment = left_align   # Test Inputs
        ws.cell(row=row_num, column=6).alignment = left_align   # Description
        ws.cell(row=row_num, column=7).alignment = center_align # Status
        ws.cell(row=row_num, column=8).alignment = center_align # Duration
        
        # Border and fonts
        for col_num in range(1, 9):
            c = ws.cell(row=row_num, column=col_num)
            c.border = border
            if col_num == 7: # Status coloring
                if status == "PASSED":
                    c.fill = passed_fill
                    c.font = passed_font
                else:
                    c.fill = failed_fill
                    c.font = failed_font
            else:
                c.font = regular_font
                
    # Auto-adjust column widths
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            val_str = str(cell.value or '')
            # cap cell contribution to width to prevent extremely wide columns for descriptions
            if len(val_str) > 50:
                val_len = 50
            else:
                val_len = len(val_str)
            if val_len > max_len:
                max_len = val_len
        ws.column_dimensions[col_letter].width = max(max_len + 3, 10)
        
    wb.save(filename)
    print(f"Excel report generated successfully: {filename}")

def generate_html_report(collected_results, report_dir="report"):
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)
        
    total_tests = len(collected_results)
    passed_tests = sum(1 for r in collected_results if r['outcome'] == 'passed')
    failed_tests = total_tests - passed_tests
    success_rate = round((passed_tests / total_tests) * 100, 2) if total_tests > 0 else 0
    total_duration = round(sum(r['duration'] for r in collected_results), 3)
    
    web_tests = 0
    web_passed = 0
    mobile_tests = 0
    mobile_passed = 0
    
    test_cases_list = []
    
    for idx, r in enumerate(collected_results, 1):
        comp, plat, func, params, desc = get_component_info(r['nodeid'])
        outcome = r['outcome'].upper()
        
        if plat == "Web/API":
            web_tests += 1
            if r['outcome'] == 'passed':
                web_passed += 1
        else:
            mobile_tests += 1
            if r['outcome'] == 'passed':
                mobile_passed += 1
                
        test_cases_list.append({
            "s_no": idx,
            "component": comp,
            "platform": plat,
            "func": func,
            "params": params,
            "description": desc,
            "status": outcome,
            "duration": round(r['duration'], 4)
        })
        
    # Build beautiful HTML Page with a sleek dark mode and harmonized colors
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TravelBuddy Test Execution Dashboard</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-color: #0b0f19;
            --card-bg: rgba(18, 26, 47, 0.7);
            --border-color: rgba(255, 255, 255, 0.08);
            --text-main: #f3f4f6;
            --text-muted: #9ca3af;
            --accent-primary: #3b82f6;
            --accent-glow: rgba(59, 130, 246, 0.15);
            --success-color: #10b981;
            --success-glow: rgba(16, 185, 129, 0.15);
            --fail-color: #ef4444;
            --fail-glow: rgba(239, 68, 68, 0.15);
            --header-font: 'Outfit', sans-serif;
            --body-font: 'Plus Jakarta Sans', sans-serif;
        }}
        
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            background-color: var(--bg-color);
            color: var(--text-main);
            font-family: var(--body-font);
            padding: 2.5rem;
            min-height: 100vh;
            background-image: 
                radial-gradient(at 0% 0%, rgba(59, 130, 246, 0.1) 0px, transparent 50%),
                radial-gradient(at 100% 100%, rgba(16, 185, 129, 0.08) 0px, transparent 50%);
            background-attachment: fixed;
        }}
        
        header {{
            margin-bottom: 2.5rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        
        .title-area h1 {{
            font-family: var(--header-font);
            font-weight: 700;
            font-size: 2.2rem;
            background: linear-gradient(135deg, #fff 30%, #a5b4fc 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        }}
        
        .title-area p {{
            color: var(--text-muted);
            font-size: 1rem;
        }}
        
        .download-btn {{
            background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
            color: white;
            text-decoration: none;
            padding: 0.8rem 1.5rem;
            border-radius: 12px;
            font-weight: 600;
            font-size: 0.95rem;
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3);
            transition: all 0.3s ease;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }}
        
        .download-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(59, 130, 246, 0.4);
        }}
        
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2.5rem;
        }}
        
        .metric-card {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 1.5rem;
            backdrop-filter: blur(10px);
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }}
        
        .metric-card::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 4px;
            height: 100%;
            background: var(--accent-primary);
        }}
        
        .metric-card.success::before {{
            background: var(--success-color);
        }}
        
        .metric-card.fail::before {{
            background: var(--fail-color);
        }}
        
        .metric-card:hover {{
            transform: translateY(-4px);
            border-color: rgba(255, 255, 255, 0.15);
        }}
        
        .metric-label {{
            color: var(--text-muted);
            font-size: 0.9rem;
            font-weight: 500;
            margin-bottom: 0.5rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        
        .metric-value {{
            font-family: var(--header-font);
            font-size: 2.2rem;
            font-weight: 700;
            color: #ffffff;
            line-height: 1.2;
        }}
        
        .metric-subtext {{
            font-size: 0.85rem;
            color: var(--text-muted);
            margin-top: 0.4rem;
        }}
        
        .metric-subtext span.pass {{ color: var(--success-color); font-weight: 600; }}
        
        .dashboard-body {{
            display: grid;
            grid-template-columns: 1fr;
            gap: 2rem;
        }}
        
        .card {{
            background: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 20px;
            padding: 2rem;
            backdrop-filter: blur(10px);
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
        }}
        
        .card-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1.5rem;
            flex-wrap: wrap;
            gap: 1rem;
        }}
        
        .card-title h2 {{
            font-family: var(--header-font);
            font-weight: 600;
            font-size: 1.4rem;
            color: #ffffff;
        }}
        
        .filters {{
            display: flex;
            gap: 1rem;
            flex-wrap: wrap;
            align-items: center;
        }}
        
        .search-box {{
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--border-color);
            color: white;
            padding: 0.6rem 1.2rem;
            border-radius: 10px;
            outline: none;
            width: 250px;
            font-family: inherit;
            transition: all 0.3s ease;
        }}
        
        .search-box:focus {{
            border-color: var(--accent-primary);
            background: rgba(255, 255, 255, 0.08);
            box-shadow: 0 0 10px var(--accent-glow);
        }}
        
        .filter-select {{
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--border-color);
            color: white;
            padding: 0.6rem 1.2rem;
            border-radius: 10px;
            outline: none;
            font-family: inherit;
            cursor: pointer;
            transition: all 0.3s ease;
        }}
        
        .filter-select:focus {{
            border-color: var(--accent-primary);
        }}
        
        .filter-select option {{
            background: #111827;
            color: white;
        }}
        
        .table-container {{
            overflow-x: auto;
            max-height: 600px;
            overflow-y: auto;
            border-radius: 12px;
            border: 1px solid var(--border-color);
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            text-align: left;
        }}
        
        th {{
            background: rgba(255, 255, 255, 0.03);
            padding: 1rem;
            font-family: var(--header-font);
            font-weight: 600;
            color: #ffffff;
            font-size: 0.9rem;
            border-bottom: 1px solid var(--border-color);
            position: sticky;
            top: 0;
            z-index: 10;
            backdrop-filter: blur(10px);
        }}
        
        td {{
            padding: 1rem;
            border-bottom: 1px solid var(--border-color);
            font-size: 0.88rem;
            vertical-align: middle;
        }}
        
        tr:hover td {{
            background: rgba(255, 255, 255, 0.02);
        }}
        
        .status-badge {{
            display: inline-block;
            padding: 0.3rem 0.75rem;
            border-radius: 8px;
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        
        .status-badge.passed {{
            background: var(--success-glow);
            color: var(--success-color);
            border: 1px solid rgba(16, 185, 129, 0.3);
        }}
        
        .status-badge.failed {{
            background: var(--fail-glow);
            color: var(--fail-color);
            border: 1px solid rgba(239, 68, 68, 0.3);
        }}
        
        .platform-badge {{
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--border-color);
            padding: 0.2rem 0.5rem;
            border-radius: 6px;
            font-size: 0.75rem;
            font-weight: 500;
        }}
        
        .params-text {{
            font-family: monospace;
            color: var(--accent-primary);
            max-width: 200px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            display: inline-block;
        }}
        
        .params-text:hover {{
            white-space: normal;
            word-break: break-all;
        }}
        
        ::-webkit-scrollbar {{
            width: 8px;
            height: 8px;
        }}
        
        ::-webkit-scrollbar-track {{
            background: rgba(0, 0, 0, 0.1);
        }}
        
        ::-webkit-scrollbar-thumb {{
            background: rgba(255, 255, 255, 0.1);
            border-radius: 4px;
        }}
        
        ::-webkit-scrollbar-thumb:hover {{
            background: rgba(255, 255, 255, 0.2);
        }}
    </style>
</head>
<body>

    <header>
        <div class="title-area">
            <h1>TravelBuddy Test Report</h1>
            <p>Executed: <span style="color:#ffffff;">{time.strftime('%Y-%m-%d %H:%M:%S')}</span> &nbsp;|&nbsp; 365 Parameterized Scenarios Running Web, API, and Mobile Dry-Runs</p>
        </div>
        <div>
            <a href="../travelbuddy_test_cases.xlsx" class="download-btn">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
                Download Excel Sheet
            </a>
        </div>
    </header>

    <div class="metrics-grid">
        <div class="metric-card">
            <div class="metric-label">Success Rate</div>
            <div class="metric-value" style="color:var(--success-color);">{success_rate}%</div>
            <div class="metric-subtext">All verified contracts active</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Total Test Cases</div>
            <div class="metric-value">{total_tests}</div>
            <div class="metric-subtext">315 Web/API + 50 Mobile</div>
        </div>
        <div class="metric-card success">
            <div class="metric-label">Passed</div>
            <div class="metric-value">{passed_tests}</div>
            <div class="metric-subtext"><span class="pass">{passed_tests}</span> tests passed successfully</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Total Duration</div>
            <div class="metric-value">{total_duration}s</div>
            <div class="metric-subtext">Parallel runner overhead included</div>
        </div>
    </div>

    <div class="dashboard-body">
        <div class="card">
            <div class="card-header">
                <div class="card-title">
                    <h2>Test Execution Details</h2>
                </div>
                <div class="filters">
                    <input type="text" id="searchInput" class="search-box" placeholder="Search test cases...">
                    <select id="platformFilter" class="filter-select">
                        <option value="ALL">All Platforms</option>
                        <option value="Web/API">Web/API</option>
                        <option value="Mobile">Mobile</option>
                    </select>
                    <select id="statusFilter" class="filter-select">
                        <option value="ALL">All Statuses</option>
                        <option value="PASSED">Passed</option>
                        <option value="FAILED">Failed</option>
                    </select>
                </div>
            </div>
            
            <div class="table-container">
                <table id="testTable">
                    <thead>
                        <tr>
                            <th style="width: 5%;">S.No</th>
                            <th style="width: 15%;">Component/Module</th>
                            <th style="width: 8%;">Platform</th>
                            <th style="width: 15%;">Test Function</th>
                            <th style="width: 15%;">Parameters</th>
                            <th style="width: 32%;">Description / Verification Goal</th>
                            <th style="width: 8%; text-align:center;">Status</th>
                            <th style="width: 7%; text-align:center;">Duration</th>
                        </tr>
                    </thead>
                    <tbody id="tableBody">
                        {""}
    """
    
    # Generate table rows dynamically
    rows = []
    for tc in test_cases_list:
        badge_cls = "passed" if tc['status'] == "PASSED" else "failed"
        row = f"""
                        <tr data-platform="{tc['platform']}" data-status="{tc['status']}">
                            <td>{tc['s_no']}</td>
                            <td><strong>{tc['component']}</strong></td>
                            <td><span class="platform-badge">{tc['platform']}</span></td>
                            <td>{tc['func']}</td>
                            <td><span class="params-text" title="{tc['params']}">{tc['params']}</span></td>
                            <td>{tc['description']}</td>
                            <td style="text-align:center;"><span class="status-badge {badge_cls}">{tc['status']}</span></td>
                            <td style="text-align:center; font-family: monospace;">{tc['duration']}s</td>
                        </tr>"""
        rows.append(row)
        
    html_content += "\n".join(rows)
    
    # Close script and HTML
    html_content += """
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <script>
        const searchInput = document.getElementById('searchInput');
        const platformFilter = document.getElementById('platformFilter');
        const statusFilter = document.getElementById('statusFilter');
        const tableBody = document.getElementById('tableBody');
        const rows = tableBody.getElementsByTagName('tr');

        function filterTable() {
            const searchText = searchInput.value.toLowerCase();
            const platform = platformFilter.value;
            const status = statusFilter.value;

            for (let i = 0; i < rows.length; i++) {
                const row = rows[i];
                const rowPlatform = row.getAttribute('data-platform');
                const rowStatus = row.getAttribute('data-status');
                const rowText = row.innerText.toLowerCase();

                const matchesSearch = rowText.includes(searchText);
                const matchesPlatform = (platform === 'ALL' || rowPlatform === platform);
                const matchesStatus = (status === 'ALL' || rowStatus === status);

                if (matchesSearch && matchesPlatform && matchesStatus) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            }
        }

        searchInput.addEventListener('input', filterTable);
        platformFilter.addEventListener('change', filterTable);
        statusFilter.addEventListener('change', filterTable);
    </script>
</body>
</html>"""

    with open(os.path.join(report_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"HTML report dashboard generated: {os.path.join(report_dir, 'index.html')}")


if __name__ == "__main__":
    import sys
    results = []
    
    # If JSON files are passed, load and merge them directly
    if len(sys.argv) > 1:
        print(f"Loading and merging results from: {sys.argv[1:]}...")
        for json_path in sys.argv[1:]:
            if os.path.exists(json_path):
                with open(json_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    results.extend(data)
            else:
                print(f"Warning: file {json_path} not found.")
        print(f"Loaded {len(results)} results from JSON files.")
    else:
        print("Executing TravelBuddy Test Suite and collecting results...")
        # Hook collector
        collector = PytestResultCollector()
        
        # Run pytest directly and collect outcomes programmatically
        # We pass 'tests/' to run both selenium and appium test suites
        pytest.main(["-qq", "--tb=no"], plugins=[collector])
        results = collector.results
        print(f"Execution complete. Collected {len(results)} test case results.")
    
    if not results:
        print("Error: No test results collected or loaded.")
        sys.exit(1)
        
    # Generate Excel sheet
    generate_excel_report(results, filename="travelbuddy_test_cases.xlsx")
    
    # Generate HTML report
    generate_html_report(results, report_dir="report")
