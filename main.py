import asyncio
import uvicorn
from fastapi import FastAPI, HTTPException
from playwright.async_api import async_playwright

app = FastAPI()

@app.get("/")
async def check_card(cc: str, plan_url: str):
    parts = cc.split('|')
    if len(parts) != 4:
        raise HTTPException(status_code=400, detail="Invalid CC format. Use CC|MM|YY|CVV")

    try:
        async with async_playwright() as p:
            # استخدام headless shell بدلاً من المتصفح الكامل لتوفير الذاكرة
            browser = await p.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox", 
                    "--disable-setuid-sandbox", 
                    "--disable-dev-shm-usage",
                    "--disable-gpu",
                    "--single-process", # تقليل استهلاك الذاكرة إلى الحد الأدنى
                    "--no-zygote"
                ]
            )
            page = await browser.new_page(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            
            # منع تحميل الصور والملفات الثقيلة لتسريع الفحص
            await page.route("**/*.{png,jpg,jpeg,gif,svg,webp,woff,woff2,ttf}", lambda route: route.abort())
            
            # فتح رابط الدفع
            await page.goto(plan_url, timeout=60000)
            await page.wait_for_timeout(5000)

            await browser.close()
            
            return {
                "Response": "PLAYWRIGHT_WORKS", 
                "Charged": "False", 
                "Approved": "False",
                "Message": "Connected to Whop successfully"
            }
            
    except Exception as e:
        return {"Response": f"ERROR: {str(e)[:80]}", "Charged": "False", "Approved": "False"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8081)
