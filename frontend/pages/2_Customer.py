import os
from html import escape
from urllib.parse import quote

import requests
import streamlit as st


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Customer Portal | Smart Return",
    page_icon="ðŸ“¦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

API = "https://smart-return-backend.onrender.com"

# Apne login page ka path (main script ke relative)
LOGIN_PAGE = "app.py"


# ==========================================
# STREAMLIT VERSION COMPATIBILITY
# ==========================================

def _stretch_kwargs():
    try:
        from packaging.version import Version
        if Version(st.__version__) >= Version("1.50.0"):
            return {"width": "stretch"}
    except Exception:
        pass
    return {"use_container_width": True}


STRETCH = _stretch_kwargs()


def render_html(content):
    """HTML render karta hai (st.html, Streamlit 1.33+)."""
    st.html(content)


# ==========================================
# LIGHT LANDING-PAGE THEME
# ==========================================
# Colors: navy #1e2d5b | teal #17807b / #2bb5b0 | pale blue #dcf2f9
# border #cfe6f0 | orange #ee5a3c | yellow #f6b73c

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

    /* ---------- Base + background circles ---------- */
    html, body, .stApp, [class*="st-"] {
        font-family: 'Poppins', Arial, sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle 120px at 150px 150px, #eaf8fc 99%, transparent 100%),
            radial-gradient(circle 95px at 420px 520px, #eaf8fc 99%, transparent 100%),
            radial-gradient(circle 400px at 60px 120px, #dcf2f9 99%, transparent 100%),
            #ffffff !important;
        color: #1e2d5b;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    [data-testid="stSidebar"],
    [data-testid="stSidebarNav"],
    [data-testid="stSidebarCollapsedControl"] {
        display: none !important;
    }

    .block-container {
        max-width: 1200px;
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    .stApp label, .stApp label p,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMetricValue"] {
        color: #1e2d5b !important;
    }

    [data-testid="stMetricLabel"],
    [data-testid="stCaptionContainer"] {
        color: #4a5a85 !important;
    }

    /* ---------- Top bar ---------- */
    .tb-brand {
        font-weight: 800;
        font-size: 22px;
        letter-spacing: .5px;
        color: #1e2d5b;
        padding-top: 6px;
    }

    .tb-nav {
        text-align: right;
        font-size: 14px;
        font-weight: 500;
        color: #0f7f7b;
        padding-top: 10px;
    }

    /* ---------- Hero ---------- */
    .hero {
        display: grid;
        grid-template-columns: 1fr 1.15fr;
        gap: 28px;
        align-items: center;
        padding: 30px 0 10px;
    }

    .hero h1.display {
        margin: 0;
        font-size: clamp(48px, 6.4vw, 84px);
        line-height: 1.04;
        font-weight: 800;
        color: #1e2d5b;
    }

    .hero-sub {
        margin-top: 14px;
        font-size: 20px;
        font-weight: 600;
        letter-spacing: 4px;
        color: #0f7f7b;
    }

    .hero-text {
        margin: 24px 0 0;
        max-width: 420px;
        font-size: 15px;
        line-height: 1.8;
        color: #1e2d5b;
    }

    .hero-pill {
        display: inline-flex;
        align-items: center;
        gap: 9px;
        margin-top: 28px;
        padding: 12px 24px;
        background: #17807b;
        color: #ffffff;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        border-radius: 30px;
    }

    .hero-pill .dot {
        width: 9px;
        height: 9px;
        border-radius: 50%;
        background: #f6b73c;
    }

    .hero svg {
        width: 100%;
        height: auto;
        display: block;
    }

    /* ---------- Step cards ---------- */
    .steps3 {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 18px;
        margin: 26px 0 34px;
    }

    .step3 {
        padding: 22px;
        background: #ffffff;
        border: 1px solid #cfe6f0;
        border-radius: 16px;
        box-shadow: 0 6px 18px rgba(30,45,91,.06);
    }

    .step3-num {
        color: #0f7f7b;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 2px;
    }

    .step3-title {
        color: #1e2d5b;
        font-weight: 700;
        font-size: 17px;
        margin: 10px 0 6px;
    }

    .step3-text {
        color: #4a5a85;
        font-size: 13px;
        line-height: 1.7;
    }

    /* ---------- Section heading ---------- */
    .sec-head {
        display: flex;
        align-items: center;
        gap: 15px;
        margin: 8px 0 22px;
    }

    .sec-icon {
        width: 48px;
        height: 48px;
        min-width: 48px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: #dcf2f9;
        border: 2px solid #2bb5b0;
        border-radius: 50%;
        font-size: 22px;
    }

    .sec-title {
        color: #1e2d5b;
        font-weight: 800;
        font-size: 26px;
    }

    .sec-hint {
        color: #4a5a85;
        font-size: 13px;
        margin-top: 2px;
    }

    /* ---------- Info panel ---------- */
    .info-panel {
        background: #f3fafd;
        border: 1px solid #cfe6f0;
        border-radius: 16px;
        padding: 22px;
    }

    .panel-heading {
        color: #1e2d5b;
        font-weight: 700;
        font-size: 20px;
        margin-bottom: 14px;
    }

    .tip {
        color: #1e2d5b;
        font-size: 13px;
        line-height: 1.7;
        padding: 12px 14px;
        border-left: 4px solid #2bb5b0;
        background: #ffffff;
        border-radius: 0 8px 8px 0;
        margin-bottom: 18px;
    }

    .list-title {
        color: #1e2d5b;
        font-weight: 700;
        font-size: 13px;
        margin-bottom: 10px;
    }

    .check-item {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 10px 12px;
        margin-bottom: 7px;
        background: #ffffff;
        border: 1px solid #e1eff5;
        border-radius: 10px;
        color: #1e2d5b;
        font-size: 13px;
    }

    .check-mark, .check-num {
        width: 24px;
        height: 24px;
        min-width: 24px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 50%;
        background: #17807b;
        color: #ffffff;
        font-size: 12px;
        font-weight: 800;
    }

    .info-row {
        display: flex;
        justify-content: space-between;
        gap: 15px;
        padding: 11px 0;
        border-top: 1px solid #e1eff5;
        font-size: 13px;
    }

    .info-label {
        color: #4a5a85;
        font-weight: 700;
    }

    .info-value {
        color: #1e2d5b;
        font-weight: 700;
        text-align: right;
        word-break: break-word;
    }

    .badge {
        display: inline-block;
        padding: 7px 14px;
        border-radius: 30px;
        font-weight: 700;
        font-size: 13px;
        margin: 10px 0;
    }

    .badge.approved { background: #dff5ea; color: #11694a; }
    .badge.rejected { background: #fde4e1; color: #a3261b; }
    .badge.pending  { background: #fff0d9; color: #8a4a00; }

    .page-footer {
        text-align: center;
        color: #4a5a85;
        font-size: 12px;
        padding: 12px;
    }

    /* ---------- Streamlit widgets ---------- */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #ffffff;
        border-color: #cfe6f0 !important;
        border-radius: 16px !important;
        box-shadow: 0 6px 18px rgba(30,45,91,.06);
    }

    [data-baseweb="input"],
    [data-baseweb="base-input"],
    [data-baseweb="textarea"],
    [data-baseweb="select"] > div {
        background: #ffffff !important;
        border-color: #cfe6f0 !important;
        border-radius: 10px !important;
    }

    [data-baseweb="input"] input,
    [data-baseweb="textarea"] textarea,
    [data-baseweb="select"] div,
    [data-testid="stNumberInput"] input {
        color: #1e2d5b !important;
        -webkit-text-fill-color: #1e2d5b !important;
    }

    /* Tabs */
    button[data-baseweb="tab"] {
        font-weight: 600;
        color: #4a5a85;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: #0f7f7b !important;
    }

    [data-baseweb="tab-highlight"] {
        background-color: #17807b !important;
    }

    [data-baseweb="tab-border"] {
        background-color: #cfe6f0 !important;
    }

    /* Buttons */
    .stButton > button,
    .stFormSubmitButton > button {
        border-radius: 30px;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        padding: 10px 24px;
        min-height: 44px;
    }

    .stButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"],
    .stButton > button[data-testid="stBaseButton-primary"],
    .stFormSubmitButton > button[data-testid="stBaseButton-primaryFormSubmit"] {
        background: #17807b !important;
        color: #ffffff !important;
        border: 2px solid #17807b !important;
    }

    .stButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button[kind="primary"]:hover {
        background: #0f6b67 !important;
        border-color: #0f6b67 !important;
    }

    .stButton > button[kind="secondary"],
    .stFormSubmitButton > button[kind="secondary"],
    .stButton > button[data-testid="stBaseButton-secondary"],
    .stFormSubmitButton > button[data-testid="stBaseButton-secondaryFormSubmit"] {
        background: #ffffff !important;
        color: #1e2d5b !important;
        border: 2px solid #1e2d5b !important;
        border-radius: 10px;
    }

    .stButton > button[kind="secondary"]:hover,
    .stFormSubmitButton > button[kind="secondary"]:hover {
        background: #1e2d5b !important;
        color: #ffffff !important;
    }

    @media(max-width:860px) {
        .hero { grid-template-columns: 1fr; }
        .steps3 { grid-template-columns: 1fr; }
        .sec-title { font-size: 22px; }
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# AUTHENTICATION
# ==========================================

def go_to_login():
    try:
        st.switch_page(LOGIN_PAGE)
    except Exception:
        st.info("Please open the login page to continue.")
        st.stop()


if not st.session_state.get("logged_in", False):
    st.error("Please login first.")
    if st.button("Go to Login", key="goto_login_1"):
        go_to_login()
    st.stop()

user = st.session_state.get("user") or {}
TOKEN = st.session_state.get("token")

if user.get("role") != "customer":
    st.error("Customer access required.")
    if st.button("Go to Login", key="goto_login_2"):
        go_to_login()
    st.stop()

if not TOKEN:
    st.error("Login token missing. Please login again.")
    if st.button("Go to Login", key="goto_login_3"):
        go_to_login()
    st.stop()

HEADERS = {"Authorization": f"Bearer {TOKEN}"}


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def api_error(response):
    try:
        data = response.json()

        if isinstance(data, dict):
            detail = data.get("detail", response.text)

            if isinstance(detail, list):
                return "; ".join(
                    str(item.get("msg", item))
                    if isinstance(item, dict) else str(item)
                    for item in detail
                )

            return str(detail)

        return response.text

    except Exception:
        return response.text


def money(value):
    try:
        return f"â‚¹{float(value):,.2f}"
    except (ValueError, TypeError):
        return "â‚¹0.00"


def api_request(method, endpoint, **kwargs):
    kwargs.setdefault("headers", HEADERS)
    kwargs.setdefault("timeout", 30)

    return requests.request(method, f"{API}{endpoint}", **kwargs)


def section_heading(icon, title, subtitle):
    render_html(
        f"""
        <div class="sec-head">
            <div class="sec-icon">{icon}</div>
            <div>
                <div class="sec-title">{escape(title)}</div>
                <div class="sec-hint">{escape(subtitle)}</div>
            </div>
        </div>
        """
    )


def show_status(status):
    status = str(status or "Pending")
    status_lower = status.lower()

    if status_lower == "approved":
        css_class, label = "approved", "âœ… Request Approved"
    elif status_lower == "rejected":
        css_class, label = "rejected", "âŒ Request Rejected"
    else:
        css_class, label = "pending", "â³ " + escape(status)

    render_html(f'<span class="badge {css_class}">{label}</span>')


def logout():
    st.session_state.logged_in = False
    st.session_state.user = None
    st.session_state.token = None
    go_to_login()


# ==========================================
# HERO ILLUSTRATION (inline SVG)
# ==========================================

ILLUSTRATION = """
<svg viewBox="0 0 600 450" role="img" aria-label="Customers managing returns on a dashboard">
  <rect x="60" y="30" width="470" height="320" rx="18" fill="#2bb5b0"/>
  <rect x="78" y="48" width="434" height="284" rx="8" fill="#ffffff"/>
  <rect x="30" y="350" width="530" height="26" rx="13" fill="#1e9d99"/>

  <rect x="96" y="66" width="110" height="10" rx="5" fill="#2bb5b0"/>
  <rect x="96" y="86" width="110" height="10" rx="5" fill="#9fdcd9"/>
  <rect x="96" y="112" width="120" height="92" rx="6" fill="#eef4f7"/>
  <circle cx="130" cy="165" r="9" fill="none" stroke="#2bb5b0" stroke-width="4"/>

  <rect x="230" y="112" width="100" height="40" rx="6" fill="#6db6e8"/>
  <rect x="230" y="162" width="100" height="14" rx="4" fill="#cfe6f6"/>
  <rect x="230" y="184" width="100" height="14" rx="4" fill="#cfe6f6"/>

  <rect x="344" y="96" width="70" height="70" rx="4" fill="#ee5a3c"/>
  <circle cx="379" cy="131" r="11" fill="none" stroke="#f6b73c" stroke-width="5"/>

  <rect x="344" y="176" width="150" height="56" rx="6" fill="#eef4f7"/>
  <rect x="356" y="190" width="40" height="28" rx="4" fill="#6db6e8"/>
  <rect x="408" y="194" width="70" height="8" rx="4" fill="#9bb3c2"/>
  <rect x="408" y="210" width="50" height="8" rx="4" fill="#9bb3c2"/>

  <rect x="96" y="226" width="110" height="80" rx="6" fill="#ee5a3c"/>
  <rect x="218" y="244" width="120" height="14" rx="4" fill="#f6b73c"/>
  <rect x="218" y="266" width="120" height="40" rx="6" fill="#eef4f7"/>
  <rect x="350" y="248" width="144" height="58" rx="6" fill="#d6ecf0"/>
  <circle cx="422" cy="266" r="9" fill="#2bb5b0"/>
  <path d="M406 296 q16 -18 32 0z" fill="#2bb5b0"/>

  <rect x="388" y="52" width="100" height="26" rx="4" fill="#f6b73c" transform="rotate(-14 438 65)"/>
  <circle cx="548" cy="24" r="10" fill="none" stroke="#f6b73c" stroke-width="5"/>
  <circle cx="575" cy="42" r="5" fill="#2bb5b0"/>

  <!-- standing person (centre) -->
  <circle cx="300" cy="150" r="14" fill="#1e2d5b"/>
  <rect x="282" y="166" width="36" height="72" rx="10" fill="#1e2d5b"/>
  <rect x="284" y="236" width="13" height="136" rx="4" fill="#5b5fc7"/>
  <rect x="303" y="236" width="13" height="136" rx="4" fill="#5b5fc7"/>
  <path d="M316 176 L350 110" stroke="#1e2d5b" stroke-width="10" stroke-linecap="round"/>

  <!-- standing person (right) -->
  <circle cx="548" cy="236" r="14" fill="#1e2d5b"/>
  <rect x="532" y="252" width="34" height="68" rx="10" fill="#8fc5ea"/>
  <rect x="534" y="318" width="12" height="108" rx="4" fill="#1e2d5b"/>
  <rect x="552" y="318" width="12" height="108" rx="4" fill="#1e2d5b"/>

  <!-- sitting person with laptop (left) -->
  <circle cx="130" cy="372" r="13" fill="#1e2d5b"/>
  <rect x="114" y="386" width="32" height="46" rx="10" fill="#ffffff" stroke="#cfe6f0"/>
  <rect x="146" y="400" width="46" height="26" rx="3" fill="#2bb5b0"/>
</svg>
"""


# ==========================================
# TOP BAR + LOGOUT
# ==========================================

hero_name = escape(str(user.get("name", "Customer")))

bar1, bar2, bar3 = st.columns([2.2, 3, 1.4], vertical_alignment="center")

with bar1:
    render_html('<div class="tb-brand">SMARTRETURN</div>')

with bar2:
    render_html('<div class="tb-nav">Customer Portal</div>')

with bar3:
    if st.button("Logout", key="logout_btn", **STRETCH):
        logout()


# ==========================================
# HERO SECTION
# ==========================================

render_html(
    f"""
    <div class="hero">
        <div>
            <h1 class="display">Smart<br>Return</h1>
            <div class="hero-sub">CUSTOMER PORTAL</div>
            <p class="hero-text">
                Register your purchase with a photo, submit a return or
                exchange in minutes and track every request with just
                your Order ID.
            </p>
            <div class="hero-pill"><span class="dot"></span>WELCOME, {hero_name.upper()}</div>
        </div>
        <div>{ILLUSTRATION}</div>
    </div>

    <div class="steps3">
        <div class="step3">
            <div class="step3-num">STEP 01</div>
            <div class="step3-title">Register your purchase</div>
            <div class="step3-text">Save the order details and the original photo.</div>
        </div>
        <div class="step3">
            <div class="step3-num">STEP 02</div>
            <div class="step3-title">Submit a return or exchange</div>
            <div class="step3-text">Tell us what went wrong and add a current photo.</div>
        </div>
        <div class="step3">
            <div class="step3-num">STEP 03</div>
            <div class="step3-title">Track your request</div>
            <div class="step3-text">Check the status with your Order ID.</div>
        </div>
    </div>
    """
)


# ==========================================
# MAIN NAVIGATION
# ==========================================

tab1, tab2, tab3 = st.tabs([
    "ðŸ›’ Register Purchase",
    "ðŸ”„ Return / Exchange",
    "ðŸ“‹ Track Request"
])


# ==========================================
# TAB 1: REGISTER PURCHASE
# ==========================================

with tab1:

    section_heading(
        "ðŸ›’",
        "Register a New Purchase",
        "Add your product details and capture its original condition."
    )

    col1, col2 = st.columns([1.1, 0.9], gap="large")

    with col1:

        with st.container(border=True):

            st.markdown("#### Product Information")

            order_id = st.text_input(
                "Order ID",
                key="purchase_order_id",
                placeholder="Example: ORD1001"
            )

            product_name = st.text_input(
                "Product Name",
                key="purchase_product_name",
                placeholder="Enter product name"
            )

            price = st.number_input(
                "Product Price (â‚¹)",
                key="purchase_price",
                min_value=1.0,
                value=1000.0,
                step=100.0
            )

            st.markdown("#### Original Product Photo")

            original_image = st.camera_input(
                "Capture original product photo",
                key="original_camera"
            )

            purchase_submit = st.button(
                "âœ“ Register Purchase",
                key="purchase_submit_btn",
                type="primary",
                **STRETCH
            )

    with col2:

        render_html(
            """
            <div class="info-panel">
                <div class="panel-heading">Before You Submit</div>

                <div class="tip">
                    Capture a clear photo of your product.
                    This image will be used later for product comparison.
                </div>

                <div class="list-title">Registration Checklist</div>

                <div class="check-item"><span class="check-mark">âœ“</span>Enter a unique Order ID</div>
                <div class="check-item"><span class="check-mark">âœ“</span>Provide the correct product name</div>
                <div class="check-item"><span class="check-mark">âœ“</span>Enter the purchase price</div>
                <div class="check-item"><span class="check-mark">âœ“</span>Capture the original product photo</div>
            </div>
            """
        )

        if original_image:
            st.image(
                original_image,
                caption="Original Product Preview",
                **STRETCH
            )

    if purchase_submit:

        if (
            not order_id.strip()
            or not product_name.strip()
            or original_image is None
        ):
            st.error("Please complete all fields and capture the product photo.")

        else:
            try:
                data = {
                    "order_id": order_id.strip(),
                    "product_name": product_name.strip(),
                    "price": price
                }

                files = {
                    "image": (
                        "original_product.jpg",
                        original_image.getvalue(),
                        "image/jpeg"
                    )
                }

                with st.spinner("Registering purchase..."):
                    response = api_request(
                        "POST", "/purchases", data=data, files=files
                    )

                if response.status_code in (200, 201):

                    result = response.json()

                    st.success("Purchase registered successfully!")

                    with st.container(border=True):

                        st.markdown("#### Purchase Confirmation")

                        c1, c2, c3 = st.columns(3)

                        c1.metric("Order ID", result.get("order_id", order_id))
                        c2.metric("Product", result.get("product_name", product_name))
                        c3.metric("Purchase Price", money(result.get("price", price)))

                        st.image(
                            original_image,
                            caption="Registered Original Product",
                            width=350
                        )

                else:
                    st.error(api_error(response))

            except requests.exceptions.RequestException as e:
                st.error(f"Backend connection error: {e}")

            except ValueError:
                st.error("Invalid response received from server.")


# ==========================================
# TAB 2: RETURN / EXCHANGE
# ==========================================

with tab2:

    section_heading(
        "ðŸ”„",
        "Return or Exchange Product",
        "Submit a request with product details and a current product photo."
    )

    col1, col2 = st.columns([1.1, 0.9], gap="large")

    with col1:

        with st.container(border=True):

            st.markdown("#### Request Information")

            return_order_id = st.text_input(
                "Order ID",
                key="return_order_id",
                placeholder="Enter your registered Order ID"
            )

            request_type = st.selectbox(
                "Request Type",
                ["Return", "Exchange"],
                key="return_request_type"
            )

            reason = st.selectbox(
                "Reason",
                [
                    "Damaged Product",
                    "Wrong Product",
                    "Size Issue",
                    "Quality Issue",
                    "Other"
                ],
                key="return_reason"
            )

            description = st.text_area(
                "Describe your problem",
                key="return_description",
                placeholder="Explain the issue with your product..."
            )

            st.markdown("#### Current Product Photo")

            return_image = st.camera_input(
                "Capture current product photo",
                key="return_camera"
            )

            return_submit = st.button(
                "Submit Return / Exchange",
                key="return_submit_btn",
                type="primary",
                **STRETCH
            )

    with col2:

        render_html(
            """
            <div class="info-panel">
                <div class="panel-heading">Important Information</div>

                <div class="tip">
                    Take a clear photo of the product in its current
                    condition. The admin can compare it with your
                    original purchase photo.
                </div>

                <div class="list-title">Request Process</div>

                <div class="check-item"><span class="check-num">1</span>Enter your Order ID</div>
                <div class="check-item"><span class="check-num">2</span>Select Return or Exchange</div>
                <div class="check-item"><span class="check-num">3</span>Choose the reason</div>
                <div class="check-item"><span class="check-num">4</span>Describe the issue</div>
                <div class="check-item"><span class="check-num">5</span>Capture the current product photo</div>
            </div>
            """
        )

        if return_image:
            st.image(
                return_image,
                caption="Current Product Preview",
                **STRETCH
            )

    if return_submit:

        if not return_order_id.strip() or return_image is None:
            st.error("Order ID and current product photo are required.")

        else:
            try:
                data = {
                    "order_id": return_order_id.strip(),
                    "request_type": request_type,
                    "reason": reason,
                    "description": description
                }

                files = {
                    "image": (
                        "returned_product.jpg",
                        return_image.getvalue(),
                        "image/jpeg"
                    )
                }

                with st.spinner("Submitting return request..."):
                    response = api_request(
                        "POST", "/returns", data=data, files=files
                    )

                if response.status_code in (200, 201):

                    result = response.json()

                    st.success(
                        result.get("message", "Request submitted successfully!")
                    )

                    with st.container(border=True):

                        st.markdown("#### Request Summary")

                        c1, c2, c3 = st.columns(3)

                        c1.metric(
                            "Product Price",
                            money(result.get("purchase_price", 0))
                        )
                        c2.metric(
                            "Deduction",
                            f"{result.get('deduction_percent', 0)}%"
                        )
                        c3.metric(
                            "Final Amount",
                            money(result.get("final_amount", 0))
                        )

                        st.divider()

                        st.write(
                            "**Deduction Amount:**",
                            money(result.get("deduction_amount", 0))
                        )

                        st.write(
                            "**Request Status:**",
                            result.get("status", "Pending")
                        )

                        st.image(
                            return_image,
                            caption="Submitted Product Photo",
                            width=350
                        )

                else:
                    st.error(api_error(response))

            except requests.exceptions.RequestException as e:
                st.error(f"Backend connection error: {e}")

            except ValueError:
                st.error("Invalid response received from server.")


# ==========================================
# TAB 3: TRACK REQUEST
# ==========================================

with tab3:

    section_heading(
        "ðŸ“‹",
        "Track Your Return / Exchange",
        "Check the latest status of your submitted request."
    )

    with st.container(border=True):

        tracking_order_id = st.text_input(
            "Order ID",
            key="tracking_order_id",
            placeholder="Enter your registered Order ID"
        )

        track_submit = st.button(
            "ðŸ” Track Request",
            key="track_submit_btn",
            type="primary",
            **STRETCH
        )

    if track_submit:

        if not tracking_order_id.strip():

            st.warning("Please enter your Order ID.")

        else:
            try:
                safe_order_id = quote(tracking_order_id.strip(), safe="")

                with st.spinner("Fetching request details..."):
                    response = api_request(
                        "GET", f"/track/{safe_order_id}", timeout=15
                    )

                if response.status_code == 200:

                    results = response.json()

                    if isinstance(results, dict):
                        results = [results]

                    if not results:

                        st.info("No return or exchange requests found.")

                    else:

                        st.success(f"{len(results)} request(s) found.")

                        for request_data in results:

                            if not isinstance(request_data, dict):
                                continue

                            with st.container(border=True):

                                request_id = str(
                                    request_data.get("request_id", "-")
                                )

                                st.markdown(f"### Request #{request_id}")

                                c1, c2, c3 = st.columns(3)

                                c1.metric(
                                    "Order ID",
                                    request_data.get("order_id", "-")
                                )
                                c2.metric(
                                    "Request Type",
                                    request_data.get("request_type", "-")
                                )
                                c3.metric(
                                    "Refund Amount",
                                    money(request_data.get("refund_amount", 0))
                                )

                                product = escape(
                                    str(request_data.get("product_name", "-"))
                                )

                                reason_text = escape(
                                    str(request_data.get("reason", "-"))
                                )

                                render_html(
                                    f"""
                                    <div class="info-row">
                                        <span class="info-label">Product</span>
                                        <span class="info-value">{product}</span>
                                    </div>
                                    <div class="info-row">
                                        <span class="info-label">Reason</span>
                                        <span class="info-value">{reason_text}</span>
                                    </div>
                                    """
                                )

                                show_status(request_data.get("status", "Pending"))

                                st.caption(
                                    "Request Time: "
                                    + str(request_data.get("request_time", "-"))
                                )

                elif response.status_code == 404:

                    st.error("No request found for this Order ID.")

                else:
                    st.error(api_error(response))

            except requests.exceptions.RequestException as e:
                st.error(f"Backend connection error: {e}")

            except ValueError:
                st.error("Invalid response received from server.")


# ==========================================
# FOOTER
# ==========================================

st.divider()

render_html(
    """
    <div class="page-footer">
        Â© Smart Return &amp; Exchange System | Customer Portal
    </div>
    """
)
