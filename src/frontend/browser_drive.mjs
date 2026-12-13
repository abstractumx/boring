import { chromium } from 'playwright';

const browser = await chromium.launch();
const context = await browser.newContext();
const page = await context.newPage();

await page.goto('http://localhost:5173/', { waitUntil: 'networkidle' });
await page.screenshot({ path: '/private/tmp/claude-501/-Users-ss777-Desktop-coding-boring/228357b4-f995-43f9-8920-4c44e9293e96/scratchpad/app_screenshot.png', fullPage: true });

console.log('✅ Screenshot saved');
console.log('Page title:', await page.title());

await browser.close();
