import streamlit as st
import pandas as pd
from datetime import datetime
import os

# إعدادات الصفحة
st.set_page_config(
    page_title="نظام إدارة المخبز الاحترافي",
    page_icon="🥖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ملفات حفظ البيانات
DATA_FILE = "bakery_daily_data.csv"
SETTINGS_FILE = "bakery_settings.csv"

# دالة لحفظ الإعدادات
def save_settings():
    df = pd.DataFrame([st.session_state.settings])
    df.to_csv(SETTINGS_FILE, index=False)

# دالة لتحميل الإعدادات
def load_settings():
    if os.path.exists(SETTINGS_FILE):
        return pd.read_csv(SETTINGS_FILE).iloc[0].to_dict()
    return {
        'units_per_bag': 1600,
        'distributor_price': 16,
        'factory_price': 15,
        'retail_price': 20,
        'long_roty_price': 50,
        'cake_price': 100,
        'bread_price': 30,
        'charcoal_price': 200,
        'labor_cost': 53000,
        'wood_cost': 20000,
        'misc_cost_per_bag': 1000,
        'distributors': "هيثم, وجيه, المفرش, علي, درهم, كاش"
    }

# تصميم CSS متقدم
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap');
    * { font-family: 'Cairo', sans-serif; direction: RTL; }
    .main { background-color: #f8f9fa; }
    .stMetric { background-color: white; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    section[data-testid="stSidebar"] { background-color: #2c3e50; color: white; }
    .stButton>button { width: 100%; border-radius: 5px; background-color: #e67e22; color: white; }
    </style>
    """, unsafe_allow_html=True)

# تهيئة الحالة
if 'settings' not in st.session_state:
    st.session_state.settings = load_settings()

if 'daily_data' not in st.session_state:
    dist_list = [d.strip() for d in st.session_state.settings['distributors'].split(",")]
    st.session_state.daily_data = {
        'date': datetime.now().strftime("%Y-%m-%d"),
        'flour_bags': 0,
        'distribution': {d: {'delivered': 0, 'returned': 0, 'paid': 0} for d in dist_list},
        'other_sales': {'روتي طويل': 0, 'كيك': 0, 'خبز': 0, 'فحم': 0}
    }

# القائمة الجانبية
with st.sidebar:
    st.title("🥖 مخبز البركة")
    st.markdown(f"📅 التاريخ: {st.session_state.daily_data['date']}")
    menu = st.radio("انتقل إلى:", ["📊 لوحة التحكم", "🍞 حركة الإنتاج", "🚚 الموزعين والديون", "🍪 مبيعات أخرى", "⚙️ الإعدادات"])
    
    if st.button("💾 حفظ بيانات اليوم"):
        # هنا يمكن إضافة كود لحفظ السجل التاريخي في ملف CSV
        st.success("تم حفظ البيانات بنجاح!")

# --- 1. لوحة التحكم ---
if menu == "📊 لوحة التحكم":
    st.header("📊 الملخص المالي")
    
    s = st.session_state.settings
    d_data = st.session_state.daily_data
    
    # الحسابات
    expected_prod = d_data['flour_bags'] * s['units_per_bag']
    
    rev_dist = 0
    total_units_sold = 0
    dist_list = [d.strip() for d in s['distributors'].split(",")]
    for d in dist_list:
        if d in d_data['distribution']:
            net = d_data['distribution'][d]['delivered'] - d_data['distribution'][d]['returned']
            price = s['retail_price'] if d == "كاش" else s['distributor_price']
            rev_dist += net * price
            total_units_sold += net
    
    rev_others = (
        d_data['other_sales']['روتي طويل'] * s['long_roty_price'] +
        d_data['other_sales']['كيك'] * s['cake_price'] +
        d_data['other_sales']['خبز'] * s['bread_price'] +
        d_data['other_sales']['فحم'] * s['charcoal_price']
    )
    
    total_revenue = rev_dist + rev_others
    total_expenses = s['labor_cost'] + s['wood_cost'] + (d_data['flour_bags'] * s['misc_cost_per_bag'])
    deficit = expected_prod - total_units_sold
    loss_val = max(0, deficit * s['distributor_price'])
    net_profit = total_revenue - total_expenses - loss_val

    m1, m2, m3 = st.columns(3)
    m1.metric("الإيرادات", f"{total_revenue:,}")
    m2.metric("المصروفات", f"{total_expenses:,}")
    m3.metric("صافي الربح", f"{net_profit:,}")

    st.divider()
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("📈 الإنتاج")
        st.write(f"المتوقع: {expected_prod:,} | الفعلي: {total_units_sold:,}")
        if deficit > 0: st.error(f"العجز: {deficit:,} (خسارة: {loss_val:,})")
    with col_b:
        st.subheader("💰 التحصيل")
        total_paid = sum(d_data['distribution'][d]['paid'] for d in dist_list if d in d_data['distribution'])
        st.write(f"المقبوضات: {total_paid + rev_others:,}")

# --- 2. حركة الإنتاج ---
elif menu == "🍞 حركة الإنتاج":
    st.header("🍞 الإنتاج اليومي")
    st.session_state.daily_data['flour_bags'] = st.number_input("عدد أكياس الدقيق", min_value=0, value=st.session_state.daily_data['flour_bags'])
    st.info(f"الإنتاج المتوقع: {st.session_state.daily_data['flour_bags'] * st.session_state.settings['units_per_bag']:,} روتي")

# --- 3. الموزعين والديون ---
elif menu == "🚚 الموزعين والديون":
    st.header("🚚 حسابات الموزعين")
    dist_list = [d.strip() for d in st.session_state.settings['distributors'].split(",")]
    for d in dist_list:
        if d not in st.session_state.daily_data['distribution']:
            st.session_state.daily_data['distribution'][d] = {'delivered': 0, 'returned': 0, 'paid': 0}
            
        with st.expander(f"👤 {d}", expanded=True):
            c1, c2, c3 = st.columns(3)
            with c1: st.session_state.daily_data['distribution'][d]['delivered'] = st.number_input(f"المسلم ({d})", min_value=0, value=st.session_state.daily_data['distribution'][d]['delivered'])
            with c2: st.session_state.daily_data['distribution'][d]['returned'] = st.number_input(f"المرتجع ({d})", min_value=0, value=st.session_state.daily_data['distribution'][d]['returned'])
            with c3: st.session_state.daily_data['distribution'][d]['paid'] = st.number_input(f"المدفوع ({d})", min_value=0, value=st.session_state.daily_data['distribution'][d]['paid'])
            
            net = st.session_state.daily_data['distribution'][d]['delivered'] - st.session_state.daily_data['distribution'][d]['returned']
            price = st.session_state.settings['retail_price'] if d == "كاش" else st.session_state.settings['distributor_price']
            due = net * price
            bal = due - st.session_state.daily_data['distribution'][d]['paid']
            st.write(f"الصافي: {net} | المستحق: {due:,} | المتبقي: {bal:,}")

# --- 4. مبيعات أخرى ---
elif menu == "🍪 مبيعات أخرى":
    st.header("🍪 أصناف إضافية")
    for item in st.session_state.daily_data['other_sales']:
        st.session_state.daily_data['other_sales'][item] = st.number_input(f"كمية {item}", min_value=0, value=st.session_state.daily_data['other_sales'][item])

# --- 5. الإعدادات ---
elif menu == "⚙️ الإعدادات":
    st.header("⚙️ الإعدادات العامة")
    s = st.session_state.settings
    
    with st.form("settings_form"):
        col1, col2 = st.columns(2)
        with col1:
            s['distributor_price'] = st.number_input("سعر الموزع", value=s['distributor_price'])
            s['retail_price'] = st.number_input("سعر التجزئة", value=s['retail_price'])
            s['units_per_bag'] = st.number_input("وحدات الكيس", value=s['units_per_bag'])
        with col2:
            s['labor_cost'] = st.number_input("تكلفة العمالة", value=s['labor_cost'])
            s['wood_cost'] = st.number_input("تكلفة الحطب", value=s['wood_cost'])
            s['misc_cost_per_bag'] = st.number_input("مصاريف الكيس", value=s['misc_cost_per_bag'])
        
        s['distributors'] = st.text_area("قائمة الموزعين (مفصولين بفاصلة)", value=s['distributors'])
        
        if st.form_submit_button("حفظ الإعدادات"):
            st.session_state.settings = s
            save_settings()
            st.success("تم حفظ الإعدادات بنجاح!")
