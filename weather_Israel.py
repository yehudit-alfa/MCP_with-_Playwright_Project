from mcp.server.fastmcp import FastMCP
from playwright.sync_api import sync_playwright
import time

# יצירת שרת ה-MCP
app = FastMCP("WeatherIsrael")

# משתנים גלובליים לשמירת מצב הדפדפן בין הפעלות הכלים
playwright_instance = None
browser = None
page = None

def ensure_browser_open():
    """פונקציית עזר פנימית לוודא שהדפדפן פתוח ומנווט לאתר"""
    global playwright_instance, browser, page
    if not playwright_instance:
        playwright_instance = sync_playwright().start()
        # headless=False כדי שנראה את הדפדפן פיזית על המסך
        browser = playwright_instance.chromium.launch(headless=False)
        page = browser.new_page()
    
    # אם אנחנו עדיין לא באתר, ננווט אליו
    if page.url == "about:blank" or "weather2day" not in page.url:
        page.goto("https://www.weather2day.co.il/forecast")
        # נמתין מעט שהדף ייטען לחלוטין
        page.wait_for_load_state("networkidle")

@app.tool()
def open_weather_forecast_israel() -> str:
    """
    פותח את הדפדפן ומנווט לדף הראשי של אתר מזג האוויר בישראל.
    """
    ensure_browser_open()
    return "הדפדפן נפתח בהצלחה וניווג לאתר התחזית של ישראל."

@app.tool()
def enter_weather_forecast_city_israel(city_name: str) -> str:
    """
    מקבל שם עיר ומזין אותה בשדה החיפוש באתר.
    """
    ensure_browser_open()
    
    # איתור שדה החיפוש לפי ה-ID או ה-Placeholder שלו באתר והזנת הטקסט
    search_selector = "input[placeholder*='חפש מקום'], input#search-input, .search-box input" 
    
    # נמתין שהאלמנט יהיה זמין ונקיש לתוכו
    page.wait_for_selector("input", timeout=5000)
    
    # ננסה למצוא את שדה החיפוש הספציפי באתר מזג האוויר
    # הערה: באתר weather2day שדה החיפוש המרכזי משתמש לרוב ב- selector ייעודי
    page.fill("input.search-station, input[type='search'], #search-text", city_name)
    
    # נמתין שנייה כדי שהרשימה הנפתחת (Dropdown) תספיק להופיע
    time.sleep(1.5)
    
    return f"העיר '{city_name}' הוזנה בהצלחה בשדה החיפוש."

@app.tool()
def select_weather_forecast_city_israel() -> str:
    """
    בוחר את המיקום הראשון שמופיע ברשימת הערים הנפתחת (Dropdown).
    """
    ensure_browser_open()
    
    # לחיצה על המקש Down ואז Enter כדי לבחור את התוצאה הראשונה ברשימה האוטומטית
    # זו דרך אמינה מאוד לעקוף אלמנטים מורכבים של Dropdown
    page.keyboard.press("ArrowDown")
    time.sleep(0.5)
    page.keyboard.press("Enter")
    
    # נמתין שהדף החדש של התחזית ייטען
    page.wait_for_load_state("load")
    
    return "העיר הראשונה נבחרה בהצלחה, ודף התחזית נפתח!"
@app.tool()
def extract_weather_data_israel() -> str:
    """
    מחלץ את תוכן דף התחזית הנוכחי, מנקה אותו ומחזיר את טקסט התחזית עבור ה-LLM.
    """
    ensure_browser_open()
    
    try:
        # נמתין שהאלמנט המרכזי של התחזית ייטען על המסך
        # באתר weather2day התחזית לרוב נמצאת בתוך דיב מרכזי או קלאס כמו forecast-text או weather-wrap
        page.wait_for_selector("body", timeout=5000)
        
        # שליפת כל הטקסט מתוך גוף הדף
        raw_text = page.inner_text("body")
        
        # ניקוי בסיסי של הטקסט כדי לא להעמיס על המודל (לוקחים רק שורות שיש בהן תוכן)
        clean_lines = [line.strip() for line in raw_text.split("\n") if len(line.strip()) > 10]
        
        # נחתוך את ה-50 שורות הראשונות הרלוונטיות כדי לשמור על קונטקסט ממוקד
        summary_text = "\n".join(clean_lines[:50])
        
        return f"נהדר! הנה תוכן דף התחזית שחולץ עבורך:\n\n{summary_text}"
        
    except Exception as e:
        return f"שגיאה בחילוץ נתוני מזג האוויר: {str(e)}"
if __name__ == "__main__":
    app.run()