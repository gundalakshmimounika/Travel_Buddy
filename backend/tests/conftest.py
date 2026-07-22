import pytest
import json
import os

class JSONResultCollector:
    def __init__(self, json_out):
        self.json_out = json_out
        self.results = []

    def pytest_runtest_logreport(self, report):
        if report.when == 'call':
            self.results.append({
                'nodeid': report.nodeid,
                'outcome': report.outcome,
                'duration': report.duration,
                'longrepr': str(report.longrepr) if report.longrepr else ""
            })

    def pytest_sessionfinish(self, session, exitstatus):
        if self.json_out:
            parent = os.path.dirname(self.json_out)
            if parent and not os.path.exists(parent):
                os.makedirs(parent)
            with open(self.json_out, "w", encoding="utf-8") as f:
                json.dump(self.results, f, indent=2)

def pytest_addoption(parser):
    parser.addoption(
        "--json-out", action="store", default="", help="JSON file path to save test results"
    )

def pytest_configure(config):
    json_out = config.getoption("--json-out")
    if json_out:
        config.pluginmanager.register(JSONResultCollector(json_out), "json_result_collector")
