import streamlit as st
import pandas as pd
from datetime import datetime

# ตั้งค่าหน้าเว็บ
st.set_page_config(
    page_title="ระบบเติมเงินโรงอาหารออนไลน์ - โรงเรียนยุพราชวิทยาลัย",
    page_icon="🌸",
    layout="centered"
)

# ==========================================
# ตกแต่ง UI แอปเป็นโทนสีชมพู (Custom CSS)
# ==========================================
st.markdown("""
    <style>
    /* พื้นหลังหลักโทนชมพูอ่อนพาสเทล */
    .stApp {
        background: linear-gradient(135deg, #fff0f5 0%, #ffe4ec 100%);
    }
    /* หัวข้อและตัวหนังสือหลัก */
    h1, h2, h3 {
        color: #c2185b !important;
    }
    /* แถบเมนูด้านข้าง (Sidebar) */
    [data-testid="stSidebar"] {
        background-color: #ffd6e7 !important;
    }
    /* ปุ่มกดหลัก (Primary Button) */
    .stButton > button[kind="primary"], .stFormSubmitButton > button {
        background-color: #e91e63 !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: bold !important;
    }
    .stButton > button[kind="primary"]:hover, .stFormSubmitButton > button:hover {
        background-color: #c2185b !important;
        box-shadow: 0 4px 10px rgba(233, 30, 99, 0.3) !important;
    }
    /* ปุ่มเลือกจำนวนเงินทั่วไป */
    .stButton > button[kind="secondary"] {
        background-color: #ffffff !important;
        color: #d81b60 !important;
        border: 2px solid #f48fb1 !important;
        border-radius: 12px !important;
        font-weight: bold !important;
    }
    .stButton > button[kind="secondary"]:hover {
        background-color: #fce4ec !important;
        border-color: #e91e63 !important;
    }
    /* การ์ดแสดงยอดเงิน (Metric) */
    [data-testid="stMetric"] {
        background-color: #ffffff;
        padding: 15px 20px;
        border-radius: 15px;
        border: 2px solid #f8bbd0;
        box-shadow: 0 2px 8px rgba(233, 30, 99, 0.08);
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 1. ข้อมูลจำลอง (Mock Database) & Session State
# ==========================================
USERS_DB = {
    "54168": {
        "password": "1234",
        "name": "น.ส. พัทธ์ธีรา ศรีเสน่ห์ (ม.4/9)",
        "balance": 105.00,
        "status": "ปกติ",
        "transactions": [
            {"วันที่/เวลา": "14 ม.ค. 2026 12:15", "รายการ": "ซื้ออาหารกลางวัน", "จำนวนเงิน (บาท)": "-45.00", "สถานะ": "สำเร็จ"},
            {"วันที่/เวลา": "13 ม.ค. 2026 08:30", "รายการ": "เติมเงินออนไลน์", "จำนวนเงิน (บาท)": "+150.00", "สถานะ": "สำเร็จ"},
        ]
    },
    "54611": {
        "password": "1234",
        "name": "น.ส. ศรัญย์ภัสสร นวลจันทร์ (ม.4/9)",
        "balance": 40.00,
        "status": "ปกติ",
        "transactions": [
            {"วันที่/เวลา": "16 ม.ค. 2026 12:15", "รายการ": "ซื้ออาหารกลางวัน", "จำนวนเงิน (บาท)": "-60.00", "สถานะ": "สำเร็จ"},
            {"วันที่/เวลา": "18 ม.ค. 2026 08:30", "รายการ": "เติมเงินออนไลน์", "จำนวนเงิน (บาท)": "+100.00", "สถานะ": "สำเร็จ"},
        ]
    },
    "54119": {
        "password": "1234",
        "name": "นาย กอร์ปกันท์ ปันใต้ (ม.4/9)",
        "balance": 50.00,
        "status": "ปกติ",
        "transactions": [
            {"วันที่/เวลา": "12 ม.ค. 2026 12:15", "รายการ": "ซื้ออาหารกลางวัน", "จำนวนเงิน (บาท)": "-20.00", "สถานะ": "สำเร็จ"},
            {"วันที่/เวลา": "13 ม.ค. 2026 08:30", "รายการ": "เติมเงินออนไลน์", "จำนวนเงิน (บาท)": "+100.00", "สถานะ": "สำเร็จ"},
        ]
    },
    "54269": {
        "password": "1234",
        "name": "นาย ปภิณวิช สุขนุ่ม (ม.4/9)",
        "balance": 70.00,
        "status": "ปกติ",
        "transactions": [
            {"วันที่/เวลา": "14 ม.ค. 2026 12:15", "รายการ": "ซื้ออาหารกลางวัน", "จำนวนเงิน (บาท)": "-50.00", "สถานะ": "สำเร็จ"},
            {"วันที่/เวลา": "15 ม.ค. 2026 08:30", "รายการ": "เติมเงินออนไลน์", "จำนวนเงิน (บาท)": "+120.00", "สถานะ": "สำเร็จ"},
        ]
    },
    "54517": {
        "password": "1234",
        "name": "นาย วรธน ปาลี (ม.4/9)",
        "balance": 80.00,
        "status": "ปกติ",
        "transactions": [
            {"วันที่/เวลา": "13 ม.ค. 2026 12:15", "รายการ": "ซื้ออาหารกลางวัน", "จำนวนเงิน (บาท)": "-40.00", "สถานะ": "สำเร็จ"},
            {"วันที่/เวลา": "17 ม.ค. 2026 08:30", "รายการ": "เติมเงินออนไลน์", "จำนวนเงิน (บาท)": "+120.00", "สถานะ": "สำเร็จ"},
        ]
    },
    "54620": {
        "password": "1234",
        "name": "น.ส. กัญญาณัฎฐ คำผัน (ม.4/9)",
        "balance": 40.00,
        "status": "ปกติ",
        "transactions": [
            {"วันที่/เวลา": "10 ม.ค. 2026 12:15", "รายการ": "ซื้ออาหารกลางวัน", "จำนวนเงิน (บาท)": "-60.00", "สถานะ": "สำเร็จ"},
            {"วันที่/เวลา": "13 ม.ค. 2026 08:30", "รายการ": "เติมเงินออนไลน์", "จำนวนเงิน (บาท)": "+100.00", "สถานะ": "สำเร็จ"},
        ]
    },
    "56867": {
        "password": "1234",
        "name": "น.ส. พัตรพิมล เงินสุข (ม.4/9)",
        "balance": 60.00,
        "status": "ปกติ",
        "transactions": [
            {"วันที่/เวลา": "14 ม.ค. 2026 12:15", "รายการ": "ซื้ออาหารกลางวัน", "จำนวนเงิน (บาท)": "-40.00", "สถานะ": "สำเร็จ"},
            {"วันที่/เวลา": "19 ม.ค. 2026 08:30", "รายการ": "เติมเงินออนไลน์", "จำนวนเงิน (บาท)": "+100.00", "สถานะ": "สำเร็จ"},
        ]
    },
    "12345": {
        "password": "admin",
        "name": "อ. สมชาย ใจดี (บุคลากร)",
        "balance": 320.00,
        "status": "ปกติ",
        "transactions": [
            {"วันที่/เวลา": "14 ม.ค. 2026 11:45", "รายการ": "ซื้อเครื่องดื่ม", "จำนวนเงิน (บาท)": "-30.00", "สถานะ": "สำเร็จ"},
        ]
    }
}

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "users_data" not in st.session_state:
    st.session_state.users_data = USERS_DB
if "page" not in st.session_state:
    st.session_state.page = "dashboard"
if "topup_amount" not in st.session_state:
    st.session_state.topup_amount = 100.0
if "last_topup" not in st.session_state:
    st.session_state.last_topup = 0.0

def go_to(page_name):
    st.session_state.page = page_name

# ==========================================
# 2. ตรวจสอบการเปิดผ่านลิงก์ยืนยันบนมือถือ (Mobile Confirm Mode)
# ==========================================
query_params = st.query_params
if query_params.get("action") == "mobile_confirm":
    m_user = query_params.get("user", "54168")
    m_amount = float(query_params.get("amount", 100))

    st.markdown("### 📱 ยืนยันการชำระเงินผ่านมือถือ")
    st.info(f"โรงเรียนยุพราชวิทยาลัย - ระบบเติมเงินโรงอาหารออนไลน์")
    st.markdown(f"""
        - **รหัสผู้รับเงิน:** `{m_user}`
        - **จำนวนเงินที่ชำระ:** **{m_amount:,.2f} บาท**
    """)

    if st.button("✅ กดยืนยันการชำระเงิน", type="primary", use_container_width=True):
        st.success(f"🎉 ยืนยันการชำระเงินจำนวน {m_amount:,.2f} บาท สำเร็จเรียบร้อย!")
        st.balloons()
        st.write("คุณสามารถปิดหน้าต่างมือถือนี้ แล้วกลับไปดูยอดเงินในระบบหลักได้เลยครับ")
        if st.button("🏠 กลับสู่ระบบหลัก", use_container_width=True):
            st.query_params.clear()
            st.rerun()
    st.stop()

# ==========================================
# 3. หน้าเข้าสู่ระบบ (Login Screen)
# ==========================================
def show_login_screen():
    st.markdown("### 🌸 โรงเรียนยุพราชวิทยาลัย (Yupparaj Wittayalai)")
    st.title("ระบบเติมเงินโรงอาหารออนไลน์")
    st.subheader("(Yupparaj Canteen Top-up)")
    st.divider()

    with st.form("login_form"):
        user_id = st.text_input("เลขประจำตัวนักเรียน / บุคลากร", placeholder="เช่น 54168")
        password = st.text_input("รหัสผ่าน", type="password", placeholder="เช่น 1234")
        submitted = st.form_submit_button("เข้าสู่ระบบ (Login)", type="primary", use_container_width=True)

        if submitted:
            if user_id in st.session_state.users_data and st.session_state.users_data[user_id]["password"] == password:
                st.session_state.logged_in = True
                st.session_state.user_id = user_id
                st.session_state.page = "dashboard"
                st.rerun()
            else:
                st.error("⚠️ ข้อมูลผิดพลาด! กรุณาตรวจสอบเลขประจำตัวหรือรหัสผ่านอีกครั้ง")

    st.caption("สำหรับนักเรียนและบุคลากรโรงเรียนยุพราชวิทยาลัยเท่านั้น")
    with st.expander("💡 ข้อมูลสำหรับทดสอบระบบ"):
        st.write("- **นักเรียน (ม.4/9):** รหัส `54168`, `54611`, `54119`, `54269`, `54517`, `54620`, `56867` | รหัสผ่าน `1234`")
        st.write("- **บุคลากร:** รหัส `12345` | รหัสผ่าน `admin`")

# ==========================================
# 4. หน้าหลัก & ตรวจสอบยอดเงิน (Main Dashboard)
# ==========================================
def show_dashboard():
    user = st.session_state.users_data[st.session_state.user_id]

    with st.sidebar:
        st.markdown("### 🌸 เมนูระบบ")
        st.write(f"ผู้ใช้งาน: **{user['name']}**")
        st.divider()
        if st.button("🏠 หน้าหลัก (Dashboard)", use_container_width=True):
            go_to("dashboard")
            st.rerun()
        if st.button("💰 เติมเงินออนไลน์ (Top-up)", use_container_width=True):
            go_to("topup")
            st.rerun()
        st.divider()
        if st.button("🚪 ออกจากระบบ (Logout)", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_id = None
            st.session_state.page = "dashboard"
            st.rerun()

    st.subheader(f"👋 ยินดีต้อนรับ: {user['name']}")

    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="💳 ยอดเงินคงเหลือปัจจุบัน", value=f"{user['balance']:,.2f} บาท")
    with col2:
        st.metric(label="🏅 สถานะบัญชี / บัตร", value=user['status'])

    st.divider()

    tab1, tab2, tab3 = st.tabs(["💰 เติมเงิน", "📜 ประวัติการเงิน", "⚙️ ข้อมูลผู้ใช้"])

    with tab1:
        st.info("ต้องการเติมเงินเข้าสู่บัญชีโรงอาหารของคุณใช่หรือไม่?")
        if st.button("➕ เติมเงินตอนนี้ (Top-up Now)", type="primary", use_container_width=True):
            go_to("topup")
            st.rerun()

    with tab2:
        st.markdown("**ประวัติการทำรายการล่าสุด (Recent Transactions)**")
        df = pd.DataFrame(user["transactions"])
        st.dataframe(df, use_container_width=True, hide_index=True)

        if st.button("➕ เติมเงินตอนนี้ (Top-up Now)", key="btn_topup_tab2", type="primary", use_container_width=True):
            go_to("topup")
            st.rerun()

    with tab3:
        st.write(f"**เลขประจำตัว:** {st.session_state.user_id}")
        st.write(f"**ชื่อ-นามสกุล:** {user['name']}")
        st.write(f"**สถานะบัตร:** {user['status']}")

# ==========================================
# 5. หน้าเติมเงิน (Top-up Screen - หลายราคา + ลิงก์มือถือ)
# ==========================================
def show_topup_screen():
    if st.button("⬅️ ย้อนกลับหน้าหลัก"):
        go_to("dashboard")
        st.rerun()

    st.title("🌸 เติมเงินออนไลน์ (Online Top-up)")
    st.write("**เลือกจำนวนเงินที่ต้องการเติม (Quick Select):**")

    # เพิ่มหลายๆ ราคา จัดเป็น 2 แถว แถวละ 4 ปุ่ม
    prices = [10, 20, 50, 100, 150, 200, 300, 500]
    row1 = st.columns(4)
    row2 = st.columns(4)

    for idx, price in enumerate(prices[:4]):
        with row1[idx]:
            if st.button(f"+{price} บ.", key=f"p_{price}", use_container_width=True):
                st.session_state.topup_amount = float(price)
    for idx, price in enumerate(prices[4:]):
        with row2[idx]:
            if st.button(f"+{price} บ.", key=f"p_{price}", use_container_width=True):
                st.session_state.topup_amount = float(price)

    amount = st.number_input(
        "หรือระบุจำนวนเงินที่ต้องการเติมเอง (บาท):",
        min_value=1.0,
        max_value=5000.0,
        value=float(st.session_state.topup_amount),
        step=10.0
    )
    st.session_state.topup_amount = amount

    # ตั้งค่าลิงก์เว็บแอปของตัวเอง (สำหรับสแกนเข้ามือถือ)
    with st.expander("📱 สแกน QR Code / เปิดลิงก์เข้ามือถือเพื่อกดยืนยัน", expanded=True):
        base_url = st.text_input(
            "URL เว็บแอปของคุณ (ถ้าเปิดบน Streamlit Cloud ให้ใส่ลิงก์เว็บของคุณที่นี่ เพื่อให้มือถือเปิดหน้าเดียวกันได้):",
            value="https://yupparaj-canteen-topup.streamlit.app",
            help="คัดลอกลิงก์หน้าเว็บของแอปคุณมาวางตรงนี้ เพื่อให้ QR Code พาเข้าสู่หน้ากดยืนยันบนมือถือของคุณ"
        )
        # สร้างลิงก์ยืนยันสำหรับมือถือ
        mobile_confirm_url = f"{base_url.rstrip('/')}/?action=mobile_confirm&user={st.session_state.user_id}&amount={amount}"

        st.write(f"ยอดชำระเงิน: **{amount:,.2f} บาท**")
        st.image(
            f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={mobile_confirm_url}",
            caption="สแกน QR Code นี้ด้วยกล้องมือถือ เพื่อเปิดหน้ากดยืนยันการชำระเงิน"
        )
        st.markdown(f"👉 **[คลิกที่นี่เพื่อทดลองเปิดหน้ายืนยันแบบมือถือ]({mobile_confirm_url})**")
        st.code(mobile_confirm_url, language="text")

    if st.button("✅ ยืนยันการเติมเงินเสร็จสิ้น (อัปเดตยอดเงินเข้าบัญชี)", type="primary", use_container_width=True):
        user = st.session_state.users_data[st.session_state.user_id]
        user["balance"] += amount
        now_str = datetime.now().strftime("%d %b %Y %H:%M")
        user["transactions"].insert(0, {
            "วันที่/เวลา": now_str,
            "รายการ": "เติมเงินออนไลน์",
            "จำนวนเงิน (บาท)": f"+{amount:,.2f}",
            "สถานะ": "สำเร็จ"
        })
        st.session_state.last_topup = amount
        go_to("success")
        st.rerun()

    if st.button("❌ ยกเลิก / ย้อนกลับหน้าหลัก", use_container_width=True):
        go_to("dashboard")
        st.rerun()

# ==========================================
# 6. หน้ายืนยันเติมเงินสำเร็จ (Top-up Success)
# ==========================================
def show_success_screen():
    user = st.session_state.users_data[st.session_state.user_id]

    st.success("🎉 เติมเงินสำเร็จ! (Top-up Success)")
    st.balloons()
    st.markdown(
        f"""
        ### ระบบได้ทำการเพิ่มยอดเงินเข้าบัญชีเรียบร้อยแล้ว
        - **จำนวนเงินที่เติม:** `+{st.session_state.last_topup:,.2f} บาท`
        - **ยอดเงินคงเหลือใหม่:** `{user['balance']:,.2f} บาท`
        """
    )
    st.info("💰 ยอดเงินใหม่พร้อมใช้งานแล้ว")

    if st.button("กลับสู่หน้าหลัก (Back to Dashboard)", type="primary", use_container_width=True):
        go_to("dashboard")
        st.rerun()

# ==========================================
# ตัวควบคุมหลัก (Main Controller)
# ==========================================
if not st.session_state.logged_in:
    show_login_screen()
else:
    if st.session_state.page == "dashboard":
        show_dashboard()
    elif st.session_state.page == "topup":
        show_topup_screen()
    elif st.session_state.page == "success":
        show_success_screen()
