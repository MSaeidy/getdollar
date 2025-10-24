import streamlit as st
import requests
from bs4 import BeautifulSoup as BS
from datetime import datetime, timedelta,timezone
import pandas as pd


# =========================
# 🎯 تنظیمات صفحه Streamlit
# =========================
st.set_page_config(
    page_title= "💰 قیمت‌های لحظه‌ای بازار ایران",
    page_icon= "📈",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown(
    """
    <h2 style='text-align:center;color:#1e40af;'>قیمت روزانه بازار ایران 📊</h2>
    <p style='text-align:center;color:#555;'> بروزرسانی مستقیم از وب</p>
    """,
    unsafe_allow_html=True
)

# =========================
# 📡 دریافت داده‌ها از سایت
# =========================
url = "https://www.tgju.org"
res = requests.get(url, timeout=10)
res.encoding = "utf-8"
soup = BS(res.text, "lxml")

# شناسه عناصر در سایت tgju
items = {
    "dollar": "l-price_dollar_rl",
    "bourse": "l-gc30",
    "sekee": "l-sekee",
    "geram18": "l-geram18",
    "tether": "l-crypto-tether-irr",
    "oil brent": "l-oil_brent",
    "ons": "l-ons"
}

# نام‌های فارسی و ایموجی برای زیبایی
name_map = {
    "dollar": "💲              دلار",
    "bourse": "📈              بورس",
    "sekee": "🪙               سکه تمام",
    "geram18": "🥇             طلای ۱۸ عیار",
    "tether": "〽️              تتر",
    "oil brent": "🛢            نفت برنت",
    "ons": "⚖️                 اونس طلا"
}

data = []
now = datetime.now(timezone.utc)
new_time = now + timedelta(hours=3,minutes=30)

for name , element_id in items.items():
    el = soup.find("li",{"id":element_id})
    if not el:
        continue

    try:
        price = el.find("span", {"class": "info-price"}).text.strip() #.replace(",", "")
        change = el.find("span", {"class": "info-change"}).text.strip() #.replace(",", "")
        update_time = new_time.strftime("%Y-%m-%d %H:%M:%S")
        # st.write(change)
        data.append({
            "name": name_map.get(name, name),
            "price": price,
            "change": change,
            "update_time": update_time

        })
    except Exception as e:
        st.error(f"error {name} : {e}")
    
# =========================
# 📋 نمایش داده‌ها
# ========================= 

if data:
    df = pd.DataFrame(data)
    # نمایش جدول با رنگ‌بندی بر اساس تغییر
    
    def color_change(val):
        if '-' in str(val):
            return 'color: red; font-weight:bold;'
        elif val.strip() == '(0%) 0':
            return 'color: gray;'
        else:
            return 'color: green; font-weight:bold;'
    
    # def bold():
    #     return "color: yellow; font-weight: bold;font-size:10rem;"
    
    st.dataframe(
        df.style.applymap(color_change, subset=['change']),
        # df.style.applymap(bold, subset=['price']),
        use_container_width=True
    )

     # زمان آخرین بروزرسانی
    st.markdown(
        f"<p style='text-align:center;color:#444;'>🕒 آخرین بروزرسانی: {new_time.strftime('%H:%M:%S')}</p>",
        unsafe_allow_html=True
    )


else:
    st.warning("❗ داده‌ای یافت نشد — احتمالاً ساختار سایت تغییر کرده است.")


# =========================
# ✨ بخش پایینی
# =========================
st.markdown(
    """
    <hr style='margin:30px 0'>
    <p style='text-align:center;color:#666;font-size:0.9rem;'>
    © 2025 | تهیه شده توسط <b>e1ee.ir</b> | داده‌ها مستقیماً از مراجع رسمی خوانده می‌شوند.
    </p>
    """,
    unsafe_allow_html=True
)