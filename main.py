import asyncio
import uvicorn
from fastapi import FastAPI, HTTPException
from playwright.async_api import async_playwright

app = FastAPI()

@app.get("/")
async def check_card(cc: str, plan_url: str):
    # التأكد من أن البطاقة بالصيغة الصحيحة
    parts = cc.split('|')
    if len(parts) != 4:
        raise HTTPException(status_code=400, detail="Invalid CC format. Use CC|MM|YY|CVV")

    try:
        # 1. تشغيل المتصفح الوهمي
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=True, 
                args=["--no-sandbox", "--disable-setuid-sandbox", "--disable-dev-shm-usage"]
            )
            page = await browser.new_page(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            
            # 2. فتح صفحة الدفع في Whop
            await page.goto(plan_url, timeout=60000)
            await page.wait_for_timeout(5000) # انتظار 5 ثواني لتحميل الصفحة

            # 3. (سيتم إضافة الكود هنا لاحقاً بعد أن نحدد الـ Selectors)
            # حالياً سنقوم بمحاكاة النتيجة فقط لتأكيد أن السيرفر يعمل
            await page.wait_for_timeout(2000)

            await browser.close()
            
            # 4. إرجاع النتيجة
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