import { chromium } from 'playwright';

const browser = await chromium.launch();
const context = await browser.newContext();
const page = await context.newPage();

// Navigate to the app
await page.goto('http://localhost:5173/', { waitUntil: 'networkidle' });

// Take a screenshot
await page.screenshot({ path: '/private/tmp/claude-501/-Users-ss777-Desktop-coding-boring/228357b4-f995-43f9-8920-4c44e9293e96/scratchpad/app_screenshot.png', fullPage: true });

// Get page content to understand the structure
console.log('Page title:', await page.title());
console.log('Page loaded successfully');

// Get all text content
const text = await page.evaluate(() => document.body.innerText);
console.log('\n=== APP CONTENT ===\n');
console.log(text.substring(0, 3000));

await browser.close();
