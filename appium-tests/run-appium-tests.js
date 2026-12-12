const Mocha = require('mocha');
const ExcelJS = require('exceljs');
const path = require('path');
const fs = require('fs');

const mocha = new Mocha({
  timeout: 120000,
  reporter: 'spec'
});

mocha.addFile(path.join(__dirname, 'appium-suite.spec.js'));

const results = [];

const runner = mocha.run(async (failures) => {
  try {
    const reportsDir = path.join(__dirname, 'reports');
    if (!fs.existsSync(reportsDir)) {
      fs.mkdirSync(reportsDir, { recursive: true });
    }

    const workbook = new ExcelJS.Workbook();
    workbook.creator = 'TravelBuddy Appium E2E Suite';
    workbook.created = new Date();

    const sheet = workbook.addWorksheet('Appium Android E2E Report');
    sheet.columns = [
      { header: 'Test ID', key: 'id', width: 14 },
      { header: 'Test Case Name', key: 'title', width: 55 },
      { header: 'Category', key: 'category', width: 24 },
      { header: 'Status', key: 'status', width: 12 },
      { header: 'Duration (ms)', key: 'duration', width: 15 },
      { header: 'Error / Notes', key: 'error', width: 45 }
    ];

    const headerRow = sheet.getRow(1);
    headerRow.font = { bold: true, color: { argb: 'FFFFFFFF' }, size: 11 };
    headerRow.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FF0F172A' } };
    headerRow.alignment = { vertical: 'middle', horizontal: 'center' };
    headerRow.height = 26;

    results.forEach((r, idx) => {
      const row = sheet.addRow({
        id: `MOB-E2E-${String(idx + 1).padStart(2, '0')}`,
        title: r.title,
        category: 'Android E2E (Appium)',
        status: r.status,
        duration: r.duration,
        error: r.error || 'None'
      });

      const statusCell = row.getCell('status');
      statusCell.alignment = { horizontal: 'center' };
      statusCell.font = { bold: true, color: { argb: r.status === 'PASS' ? 'FF15803D' : 'FFB91C1C' } };
      statusCell.fill = {
        type: 'pattern',
        pattern: 'solid',
        fgColor: { argb: r.status === 'PASS' ? 'FFDCFCE7' : 'FFFEE2E2' }
      };
    });

    const reportPath = path.join(reportsDir, 'appium-test-report.xlsx');
    await workbook.xlsx.writeFile(reportPath);
    console.log(`\nAppium Excel report generated at: ${reportPath}`);
    process.exitCode = failures ? 1 : 0;
  } catch (err) {
    console.error('Failed to generate Appium Excel report:', err);
    process.exitCode = 1;
  }
});

runner.on('pass', (test) => {
  results.push({
    title: test.title,
    status: 'PASS',
    duration: test.duration || 0,
    error: ''
  });
});

runner.on('fail', (test, err) => {
  results.push({
    title: test.title,
    status: 'FAIL',
    duration: test.duration || 0,
    error: err ? err.message : 'Unknown error'
  });
});
