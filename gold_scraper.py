import requests
from bs4 import BeautifulSoup
import csv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time

link = "https://market.isagha.com/prices"
gold_details = []

def scrape_gold_prices():
    """استخدام Selenium لسحب البيانات والصور"""
    
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    
    try:
        print("🔍 جاري فتح المتصفح...")
        
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
        driver.get(link)
        
        print("⏳ انتظار تحميل البيانات...")
        time.sleep(5)
        
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, "html.parser")
        
        golds = soup.find_all("div", {"class": "isagha-panel"})
        
        print(f"✅ تم العثور على {len(golds)} عيار\n")
        
        for n, gold_item in enumerate(golds, 1):
            try:
                # العيار
                gauge_elem = gold_item.find("span")
                gauge = gauge_elem.text.strip() if gauge_elem else f"عيار_{n}"
                
                # القيم
                values = gold_item.find_all("div", {"class": "value"})
                states = gold_item.find_all("div", {"class": "state"})
                
                sell_img_base64 = ""
                buy_img_base64 = ""
                
                print(f"\n--- {gauge} ---")
                
                # سعر البيع (القيمة الأولى)
                if len(values) > 0:
                    sell_img = values[0].find("img", {"class": "price-cell"})
                    if sell_img and sell_img.get("src"):
                        # الصورة موجودة كـ Base64 في src مباشرة
                        sell_img_base64 = sell_img.get("src")
                        print(f"✅ تم استخراج صورة البيع (Base64)")
                        print(f"   حجم البيانات: {len(sell_img_base64)} حرف")
                
                # سعر الشراء (القيمة الثانية)
                if len(values) > 1:
                    buy_img = values[1].find("img", {"class": "price-cell"})
                    if buy_img and buy_img.get("src"):
                        # الصورة موجودة كـ Base64 في src مباشرة
                        buy_img_base64 = buy_img.get("src")
                        print(f"✅ تم استخراج صورة الشراء (Base64)")
                        print(f"   حجم البيانات: {len(buy_img_base64)} حرف")
                
                # التغيير والحالة
                status_value = values[2].text.strip() if len(values) > 2 else "غير متوفر"
                status = states[2].text.strip() if len(states) > 2 else "غير متوفر"
                
                print(f"الحالة: {status} | التغيير: {status_value}")
                
                # حفظ البيانات مع الصور
                gold_details.append({
                    "العيار": gauge,
                    "صورة_سعر_البيع": sell_img_base64 if sell_img_base64 else "لا توجد",
                    "صورة_سعر_الشراء": buy_img_base64 if buy_img_base64 else "لا توجد",
                    "الحالة": status,
                    "التغيير": status_value
                })
                
            except Exception as e:
                print(f"⚠️ خطأ في معالجة العيار {n}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        driver.quit()
        print("\n✅ تم إغلاق المتصفح\n")
        
    except Exception as e:
        print(f"❌ خطأ: {e}")
        import traceback
        traceback.print_exc()

def save_to_csv():
    """حفظ البيانات في CSV مع الصور"""
    if not gold_details:
        print("❌ لا توجد بيانات للحفظ!")
        return
    
    fieldnames = ["العيار", "صورة_سعر_البيع", "صورة_سعر_الشراء", "الحالة", "التغيير"]
    path = "D:/gold_prices.csv"
    
    try:
        with open(path, "w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(gold_details)
            print(f"✅ تم حفظ الملف بنجاح!")
            print(f"📂 المسار: {path}")
            print(f"📊 عدد السجلات: {len(gold_details)}")
            print(f"\n💡 الصور محفوظة كـ Base64 Data URL")
            print(f"   يمكنك عرضها مباشرة في HTML:")
            print(f'   <img src="{{القيمة من CSV}}" />')
    except Exception as e:
        print(f"❌ خطأ في حفظ الملف: {e}")
        import traceback
        traceback.print_exc()

def create_html_viewer():
    """إنشاء ملف HTML لعرض البيانات مع الصور"""
    if not gold_details:
        return
    
    html_content = """
<!DOCTYPE html>
<html dir="rtl" lang="ar">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>أسعار الذهب</title>
    <style>
        body { font-family: Arial, sans-serif; padding: 20px; background: #f5f5f5; }
        table { width: 100%; border-collapse: collapse; background: white; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        th, td { padding: 15px; text-align: center; border: 1px solid #ddd; }
        th { background: #4CAF50; color: white; }
        tr:hover { background: #f9f9f9; }
        img { max-width: 150px; height: auto; }
        h1 { text-align: center; color: #333; }
    </style>
</head>
<body>
    <h1>🏆 أسعار الذهب اليوم</h1>
    <table>
        <thead>
            <tr>
                <th>العيار</th>
                <th>سعر البيع</th>
                <th>سعر الشراء</th>
                <th>الحالة</th>
                <th>التغيير</th>
            </tr>
        </thead>
        <tbody>
"""
    
    for item in gold_details:
        html_content += f"""
            <tr>
                <td><strong>{item['العيار']}</strong></td>
                <td><img src="{item['صورة_سعر_البيع']}" alt="سعر البيع" /></td>
                <td><img src="{item['صورة_سعر_الشراء']}" alt="سعر الشراء" /></td>
                <td>{item['الحالة']}</td>
                <td>{item['التغيير']}</td>
            </tr>
"""
    
    html_content += """
        </tbody>
    </table>
</body>
</html>
"""
    
    html_path = "D:/gold_prices.html"
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"\n🌐 تم إنشاء ملف HTML لعرض البيانات:")
    print(f"📂 المسار: {html_path}")
    print(f"💡 افتح الملف في المتصفح لرؤية الصور!")

# التشغيل
if __name__ == "__main__":
    print("=" * 60)
    print("🏆 برنامج استخراج أسعار الذهب مع الصور")
    print("=" * 60 + "\n")
    
    scrape_gold_prices()
    save_to_csv()
    create_html_viewer()
    
    print("\n" + "=" * 60)
    print("🎉 انتهى البرنامج بنجاح!")
    print("=" * 60)