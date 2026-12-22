import streamlit as st
import pandas as pd
from datetime import datetime

# ตั้งค่าหน้าเว็บ
st.set_page_config(
    page_title="ระบบเติมเงินโรงอาหารออนไลน์ - โรงเรียนยุพราชวิทยาลัย",
    page_icon="🏫",
    layout="centered"
)
# --- ส่วนที่เพิ่มเข้ามา: ใส่สีพื้นหลังและตกแต่ง UI ด้วย CSS ---

page_bg_css = """

<style>

/* เปลี่ยนสีพื้นหลังหน้าเว็บหลัก (แบบไล่เฉดสี) */

[data-testid="stAppViewContainer"] {

background: linear-gradient(135deg, #e0f2fe 0%, #f0f9ff 50%, #dbeafe 100%);

}



/* เปลี่ยนสีพื้นหลังแถบเมนูด้านซ้าย (Sidebar) */

[data-testid="stSidebar"] {

background-color: #1e3a8a;

}



/* เปลี่ยนสีตัวอักษรใน Sidebar ให้เป็นสีขาว */

[data-testid="stSidebar"] * {

color: #ffffff !important;

}



/* เปลี่ยนสีพื้นหลังแถบ Header ด้านบนให้โปร่งใส */

[data-testid="stHeader"] {

background-color: rgba(0, 0, 0, 0);

}



/* ตกแต่งกล่อง Metric (ยอดเงินคงเหลือ) ให้มีพื้นหลังสีขาวและเงา */

[data-testid="stMetric"] {

background-color: #ffffff;

padding: 15px 20px;

border-radius: 12px;

box-shadow: 0 4px 6px rgba(0, 0, 0, 0.08);

border-left: 6px solid #2563eb;

}



/* ตกแต่งปุ่มกดใน Sidebar ให้อ่านง่าย */

[data-testid="stSidebar"] button {

background-color: #ef4444 !important;

border: none !important;

}

</style>

""" 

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
            {"วันที่/เวลา": "16 ม.ค. 2026 12:15", "รายการ": "ซื้ออาหารกลางวัน", "จำนวนเงิน (บาท)": "-60", "สถานะ": "สำเร็จ"},
            {"วันที่/เวลา": "18 ม.ค. 2026 08:30", "รายการ": "เติมเงินออนไลน์", "จำนวนเงิน (บาท)": "+100.00", "สถานะ": "สำเร็จ"},
       ]
    },
    "54119": {
        "password": "1234",
        "name": "นาย กอร์ปกันท์ ปันใต้ (ม.4/9)",
        "balance": 50.00,
        "status": "ปกติ",
        "transactions": [
            {"วันที่/เวลา": "12 ม.ค. 2026 12:15", "รายการ": "ซื้ออาหารกลางวัน", "จำนวนเงิน (บาท)": "-20", "สถานะ": "สำเร็จ"},
            {"วันที่/เวลา": "13 ม.ค. 2026 08:30", "รายการ": "เติมเงินออนไลน์", "จำนวนเงิน (บาท)": "+100.00", "สถานะ": "สำเร็จ"},
      ]
    },
    "54269": {
        "password": "1234",
        "name": "นาย ปภิณวิช สุขนุ่ม (ม.4/9)",
        "balance": 70.00,
        "status": "ปกติ",
        "transactions": [
            {"วันที่/เวลา": "14 ม.ค. 2026 12:15", "รายการ": "ซื้ออาหารกลางวัน", "จำนวนเงิน (บาท)": "-50", "สถานะ": "สำเร็จ"},
            {"วันที่/เวลา": "15 ม.ค. 2026 08:30", "รายการ": "เติมเงินออนไลน์", "จำนวนเงิน (บาท)": "+120.00", "สถานะ": "สำเร็จ"},
      ]
    },
    "54517": {
        "password": "1234",
        "name": "นาย วรธน ปาลี (ม.4/9)",
        "balance": 80.00,
        "status": "ปกติ",
        "transactions": [
            {"วันที่/เวลา": "13 ม.ค. 2026 12:15", "รายการ": "ซื้ออาหารกลางวัน", "จำนวนเงิน (บาท)": "-40", "สถานะ": "สำเร็จ"},
            {"วันที่/เวลา": "17 ม.ค. 2026 08:30", "รายการ": "เติมเงินออนไลน์", "จำนวนเงิน (บาท)": "+120.00", "สถานะ": "สำเร็จ"},
      ]
    },
    "54620": {
        "password": "1234",
        "name": "น.ส. กัญญาณัฎฐ คำผัน (ม.4/9)",
        "balance": 40.00,
        "status": "ปกติ",
        "transactions": [
            {"วันที่/เวลา": "10 ม.ค. 2026 12:15", "รายการ": "ซื้ออาหารกลางวัน", "จำนวนเงิน (บาท)": "-60", "สถานะ": "สำเร็จ"},
            {"วันที่/เวลา": "13 ม.ค. 2026 08:30", "รายการ": "เติมเงินออนไลน์", "จำนวนเงิน (บาท)": "+100.00", "สถานะ": "สำเร็จ"},
      ]
    },
    "56867": {
        "password": "1234",
        "name": "น.ส. พัตรพิมล เงินสุข (ม.4/9)",
        "balance": 60.00,
        "status": "ปกติ",
        "transactions": [
            {"วันที่/เวลา": "14 ม.ค. 2026 12:15", "รายการ": "ซื้ออาหารกลางวัน", "จำนวนเงิน (บาท)": "-40", "สถานะ": "สำเร็จ"},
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
# 2. หน้าเข้าสู่ระบบ (Login Screen)
# ==========================================
def show_login_screen():
    st.markdown("### 🏫 โรงเรียนยุพราชวิทยาลัย (Yupparaj Wittayalai)")
    st.title("ระบบเติมเงินโรงอาหารออนไลน์")
    st.subheader("(Yupparaj Canteen Top-up)")
    st.divider()

    with st.form("login_form"):
        user_id = st.text_input("เลขประจำตัวนักเรียน / บุคลากร", placeholder="เช่น 65001")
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

# ==========================================
# 3. หน้าหลัก & ตรวจสอบยอดเงิน (Main Dashboard)
# ==========================================
def show_dashboard():
    user = st.session_state.users_data[st.session_state.user_id]

    with st.sidebar:
        st.markdown("### 🏫 เมนูระบบ")
        st.write(f"ผู้ใช้งาน: **{user['name']}**")
        st.divider()
        if st.button("🏠 หน้าหลัก (Dashboard)", use_container_width=True):
            go_to("dashboard")
            st.rerun()
        if st.button("💰 เติมเงินออนไลน์ (Top-up)", use_container_width=True):
            go_to("topup")
            st.rerun()
        st.divider()
        if st.button("🚪 ออกจากระบบ (Logout)", type="secondary", use_container_width=True):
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
# 4. หน้าเติมเงิน (Top-up Screen)
# ==========================================
def show_topup_screen():
    if st.button("⬅️ ย้อนกลับหน้าหลัก"):
        go_to("dashboard")
        st.rerun()

    st.title("เติมเงินออนไลน์ (Online Top-up)")
    st.write("**เลือกจำนวนเงินด่วน (Quick Select):**")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("+20 บาท", use_container_width=True):
            st.session_state.topup_amount = 20.0
        if st.button("+100 บาท", use_container_width=True):
            st.session_state.topup_amount = 100.0
    with c2:
        if st.button("+50 บาท", use_container_width=True):
            st.session_state.topup_amount = 50.0
        if st.button("+200 บาท", use_container_width=True):
            st.session_state.topup_amount = 200.0

    amount = st.number_input(
        "หรือป้อนจำนวนเงินที่ต้องการเติม (บาท):",
        min_value=1.0,
        max_value=5000.0,
        value=float(st.session_state.topup_amount),
        step=10.0
    )
    st.session_state.topup_amount = amount

    with st.expander("📱 แสดง QR Code (PromptPay) สำหรับชำระเงิน", expanded=True):
        st.write(f"ยอดชำระเงิน: **{amount:,.2f} บาท**")
        st.image(
            f"https://api.qrserver.com/v1/create-qr-code/?size=180x180&data=YupparajCanteenTopup-{amount}",
            caption="สแกน QR Code เพื่อชำระเงิน"
        )
        st.caption("💡 โหมดจำลอง: กดปุ่ม 'ยืนยันการเติมเงิน' ด้านล่างเพื่อทดสอบระบบ")

    if st.button("✅ ยืนยันการเติมเงิน (Confirm Top-up)", type="primary", use_container_width=True):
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
# 5. หน้ายืนยันเติมเงินสำเร็จ (Top-up Success)
# ==========================================
def show_success_screen():
    user = st.session_state.users_data[st.session_state.user_id]

    st.success("🎉 เติมเงินสำเร็จ! (Top-up Success)")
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
