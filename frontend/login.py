import streamlit as st
import requests
import os
from html import escape


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Smart Return | Account",
    page_icon=":material/build:",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# API CONFIGURATION
# ==========================================

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")


# ==========================================
# LOAD CSS
# ==========================================

CSS_PATH = os.path.join(
    os.path.dirname(__file__),
    "assets",
    "style.css"
)

if os.path.exists(CSS_PATH):
    with open(CSS_PATH, "r", encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )


# ==========================================
# CUSTOM STYLING (UI ONLY)
# ==========================================

st.markdown(
    """
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --ink: #0f2a33;
        --ink-soft: #3d5560;
        --muted: #6b818b;
        --paper: #f2f6f7;
        --surface: #ffffff;
        --line: #dbe5e8;
        --brand: #0e7c7b;
        --brand-dark: #0a5f5e;
        --brand-tint: #e3f2f1;
        --signal: #f2a541;
        --radius-lg: 20px;
        --radius-md: 12px;
        --radius-sm: 9px;
    }

    html, body, [class*="css"], .stApp, button, input, textarea {
        font-family: 'Manrope', system-ui, -apple-system, 'Segoe UI', sans-serif;
    }

    .stApp {
        background-color: var(--paper);
        color: var(--ink);
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 1200px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* ---------- Containers ---------- */

    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: var(--surface);
        border-radius: var(--radius-lg);
        border-color: var(--line);
    }

    /* ---------- Hero ---------- */

    .hero {
        background: linear-gradient(135deg, #0f2a33 0%, #124a52 100%);
        border-radius: var(--radius-lg);
        padding: 44px 48px;
        color: #ffffff;
        position: relative;
        overflow: hidden;
    }

    .hero::after {
        content: "";
        position: absolute;
        right: -60px;
        top: -60px;
        width: 260px;
        height: 260px;
        border-radius: 50%;
        border: 38px solid rgba(242, 165, 65, 0.18);
    }

    .hero-title {
        font-size: 38px;
        font-weight: 800;
        line-height: 1.15;
        letter-spacing: -0.02em;
        margin: 0 0 12px 0;
        max-width: 640px;
    }

    .hero-subtitle {
        font-size: 16px;
        line-height: 1.6;
        color: #c5d8dc;
        max-width: 560px;
        margin: 0 0 18px 0;
    }

    .hero-badge {
        display: inline-block;
        background: rgba(242, 165, 65, 0.16);
        color: #f7c77f;
        border: 1px solid rgba(242, 165, 65, 0.4);
        border-radius: 999px;
        padding: 5px 14px;
        font-size: 13px;
        font-weight: 600;
    }

    /* ---------- Feature cards ---------- */

    .feature-card {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: var(--radius-lg);
        padding: 22px 24px;
        height: 100%;
    }

    .feature-icon {
        width: 44px;
        height: 44px;
        border-radius: var(--radius-md);
        background: var(--brand-tint);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 22px;
        margin-bottom: 14px;
    }

    .feature-title {
        font-size: 17px;
        font-weight: 700;
        color: var(--ink);
        margin-bottom: 4px;
    }

    .feature-description {
        font-size: 14px;
        line-height: 1.5;
        color: var(--muted);
    }

    /* ---------- Info panel ---------- */

    .panel-title {
        font-size: 26px;
        font-weight: 800;
        color: var(--ink);
        letter-spacing: -0.01em;
        margin-bottom: 6px;
    }

    .panel-text {
        font-size: 15px;
        line-height: 1.6;
        color: var(--ink-soft);
        margin-bottom: 20px;
    }

    .panel-heading {
        font-size: 16px;
        font-weight: 700;
        color: var(--ink);
        margin-bottom: 12px;
    }

    .benefit {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 11px 14px;
        margin-bottom: 8px;
        background: var(--paper);
        border-radius: var(--radius-md);
        font-size: 14.5px;
        font-weight: 500;
        color: var(--ink);
    }

    .benefit-check {
        flex: 0 0 22px;
        height: 22px;
        border-radius: 50%;
        background: var(--brand);
        color: #fff;
        font-size: 12px;
        font-weight: 800;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    /* ---------- Account access ---------- */

    .access-title {
        font-size: 24px;
        font-weight: 800;
        color: var(--ink);
        margin-bottom: 2px;
    }

    .access-caption {
        font-size: 14px;
        color: var(--muted);
        margin-bottom: 8px;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background: var(--paper);
        padding: 5px;
        border-radius: var(--radius-md);
        border-bottom: none;
    }

    .stTabs [data-baseweb="tab"] {
        flex: 1;
        justify-content: center;
        height: 42px;
        border-radius: var(--radius-sm);
        font-weight: 600;
        color: var(--ink-soft);
        background: transparent;
    }

    .stTabs [aria-selected="true"] {
        background: var(--surface);
        color: var(--brand-dark);
        box-shadow: 0 1px 3px rgba(15, 42, 51, 0.12);
    }

    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] {
        display: none;
    }

    .stTabs [data-baseweb="tab-panel"] {
        padding-top: 1.2rem;
    }

    /* ---------- Inputs ---------- */

    .stTextInput label p {
        font-weight: 600;
        font-size: 14px;
        color: var(--ink);
    }

    .stTextInput input {
        border-radius: var(--radius-sm);
        border: 1px solid var(--line);
        background: #fbfdfd;
        padding: 11px 14px;
    }

    .stTextInput div[data-baseweb="input"] {
        border-radius: var(--radius-sm);
        border-color: var(--line);
        background: #fbfdfd;
    }

    .stTextInput div[data-baseweb="input"]:focus-within {
        border-color: var(--brand);
        box-shadow: 0 0 0 3px rgba(14, 124, 123, 0.18);
    }

    .stCheckbox label p {
        font-size: 13.5px;
        color: var(--ink-soft);
    }

    /* ---------- Buttons ---------- */

    .stButton > button {
        border-radius: var(--radius-sm);
        font-weight: 700;
        min-height: 46px;
        border: 1px solid var(--line);
        transition: background-color 0.15s ease, border-color 0.15s ease;
    }

    .stButton > button[kind="primary"] {
        background-color: var(--brand);
        border-color: var(--brand);
        color: #ffffff;
    }

    .stButton > button[kind="primary"]:hover {
        background-color: var(--brand-dark);
        border-color: var(--brand-dark);
        color: #ffffff;
    }

    .stButton > button:focus-visible {
        outline: 3px solid rgba(242, 165, 65, 0.6);
        outline-offset: 2px;
    }

    /* ---------- Alerts ---------- */

    [data-testid="stAlert"] {
        border-radius: var(--radius-md);
    }

    /* ---------- Logged-in profile ---------- */

    .page-title {
        font-size: 30px;
        font-weight: 800;
        color: var(--ink);
        letter-spacing: -0.01em;
        margin-bottom: 2px;
    }

    .page-caption {
        font-size: 15px;
        color: var(--muted);
        margin-bottom: 18px;
    }

    .profile-head {
        display: flex;
        align-items: center;
        gap: 16px;
        margin-bottom: 18px;
    }

    .avatar {
        width: 56px;
        height: 56px;
        border-radius: 50%;
        background: var(--brand);
        color: #fff;
        font-size: 22px;
        font-weight: 800;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    .profile-name {
        font-size: 20px;
        font-weight: 700;
        color: var(--ink);
    }

    .profile-email {
        font-size: 14px;
        color: var(--muted);
    }

    .info-row {
        display: flex;
        justify-content: space-between;
        gap: 16px;
        padding: 12px 0;
        border-top: 1px solid var(--line);
        font-size: 14.5px;
    }

    .info-label {
        color: var(--muted);
        font-weight: 600;
    }

    .info-value {
        color: var(--ink);
        font-weight: 600;
        text-align: right;
        word-break: break-all;
    }

    [data-testid="stMetric"] {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: var(--radius-md);
        padding: 14px 18px;
    }

    [data-testid="stMetricLabel"] p {
        color: var(--muted);
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: var(--ink);
        font-weight: 800;
    }

    /* ---------- Footer ---------- */

    .footer-text {
        color: var(--muted);
        text-align: center;
        font-size: 13px;
        padding: 6px 0;
    }


    /* ---------- Animations ---------- */

    @keyframes riseIn {
        from { opacity: 0; transform: translateY(14px); }
        to   { opacity: 1; transform: translateY(0); }
    }

    @keyframes floatRing {
        0%, 100% { transform: translate(0, 0) rotate(0deg); }
        50%      { transform: translate(-14px, 12px) rotate(12deg); }
    }

    @keyframes pulseDot {
        0%   { box-shadow: 0 0 0 0 rgba(242, 165, 65, 0.6); }
        70%  { box-shadow: 0 0 0 9px rgba(242, 165, 65, 0); }
        100% { box-shadow: 0 0 0 0 rgba(242, 165, 65, 0); }
    }

    @keyframes shimmer {
        0%   { background-position: -200% 0; }
        100% { background-position: 200% 0; }
    }

    .hero {
        animation: riseIn 0.7s ease both;
    }

    .hero::after {
        animation: floatRing 9s ease-in-out infinite;
    }

    .hero-badge::before {
        content: "";
        display: inline-block;
        width: 8px;
        height: 8px;
        margin-right: 8px;
        border-radius: 50%;
        background: var(--signal);
        animation: pulseDot 2s infinite;
    }

    .feature-card {
        animation: riseIn 0.6s ease both;
        transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
    }

    [data-testid="stColumn"]:nth-child(2) .feature-card { animation-delay: 0.12s; }
    [data-testid="stColumn"]:nth-child(3) .feature-card { animation-delay: 0.24s; }

    .feature-card:hover {
        transform: translateY(-6px);
        border-color: var(--brand);
        box-shadow: 0 14px 30px rgba(14, 124, 123, 0.14);
    }

    .feature-icon {
        transition: transform 0.3s ease, background-color 0.3s ease;
    }

    .feature-card:hover .feature-icon {
        transform: scale(1.12) rotate(-6deg);
        background: #cdeae8;
    }

    .benefit {
        transition: transform 0.2s ease, background-color 0.2s ease;
    }

    .benefit:hover {
        transform: translateX(6px);
        background: var(--brand-tint);
    }

    .stButton > button {
        transition: transform 0.15s ease, box-shadow 0.15s ease,
                    background-color 0.15s ease, border-color 0.15s ease;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 18px rgba(14, 124, 123, 0.22);
    }

    .stButton > button:active {
        transform: translateY(0);
        box-shadow: none;
    }

    .stTabs [data-baseweb="tab"] {
        transition: background-color 0.2s ease, color 0.2s ease;
    }

    /* ---------- Website sections ---------- */

    .section {
        margin-top: 64px;
    }

    .section-head {
        text-align: center;
        max-width: 640px;
        margin: 0 auto 32px auto;
    }

    .section-title {
        font-size: 30px;
        font-weight: 800;
        color: var(--ink);
        letter-spacing: -0.02em;
        margin-bottom: 8px;
    }

    .section-sub {
        font-size: 15.5px;
        line-height: 1.6;
        color: var(--muted);
    }

    .steps {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 18px;
        position: relative;
    }

    .step {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: var(--radius-lg);
        padding: 24px 22px;
        transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
    }

    .step:hover {
        transform: translateY(-6px);
        border-color: var(--signal);
        box-shadow: 0 14px 30px rgba(15, 42, 51, 0.1);
    }

    .step-num {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        background: var(--ink);
        color: #fff;
        font-weight: 800;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 14px;
    }

    .step-title {
        font-size: 16.5px;
        font-weight: 700;
        color: var(--ink);
        margin-bottom: 6px;
    }

    .step-text {
        font-size: 14px;
        line-height: 1.55;
        color: var(--muted);
    }

    .faq {
        max-width: 820px;
        margin: 0 auto;
    }

    .faq details {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: var(--radius-md);
        padding: 4px 20px;
        margin-bottom: 10px;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }

    .faq details[open] {
        border-color: var(--brand);
        box-shadow: 0 6px 16px rgba(14, 124, 123, 0.1);
    }

    .faq summary {
        cursor: pointer;
        list-style: none;
        padding: 14px 0;
        font-weight: 700;
        font-size: 15.5px;
        color: var(--ink);
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 12px;
    }

    .faq summary::-webkit-details-marker {
        display: none;
    }

    .faq summary::after {
        content: "+";
        font-size: 22px;
        font-weight: 600;
        color: var(--brand);
        transition: transform 0.25s ease;
    }

    .faq details[open] summary::after {
        transform: rotate(45deg);
    }

    .faq .answer {
        padding: 0 0 16px 0;
        font-size: 14.5px;
        line-height: 1.65;
        color: var(--ink-soft);
        animation: riseIn 0.3s ease both;
    }

    .cta {
        margin-top: 64px;
        background: linear-gradient(120deg, #0e7c7b, #124a52, #0e7c7b);
        background-size: 200% 100%;
        animation: shimmer 10s linear infinite;
        border-radius: var(--radius-lg);
        padding: 40px 32px;
        text-align: center;
        color: #fff;
    }

    .cta-title {
        font-size: 28px;
        font-weight: 800;
        letter-spacing: -0.01em;
        margin-bottom: 8px;
    }

    .cta-text {
        font-size: 15.5px;
        color: #d3e6e8;
        max-width: 520px;
        margin: 0 auto;
        line-height: 1.6;
    }

    .site-footer {
        margin-top: 64px;
        background: var(--ink);
        border-radius: var(--radius-lg);
        padding: 44px 44px 20px 44px;
        color: #c5d8dc;
    }

    .footer-grid {
        display: grid;
        grid-template-columns: 1.6fr 1fr 1fr 1.3fr;
        gap: 32px;
    }

    .footer-brand {
        font-size: 20px;
        font-weight: 800;
        color: #fff;
        margin-bottom: 10px;
    }

    .footer-about {
        font-size: 14px;
        line-height: 1.65;
        color: #9db4ba;
        max-width: 300px;
    }

    .footer-col-title {
        font-size: 14px;
        font-weight: 700;
        color: #fff;
        margin-bottom: 14px;
    }

    .footer-link {
        display: block;
        font-size: 14px;
        color: #9db4ba;
        margin-bottom: 10px;
        text-decoration: none;
        transition: color 0.2s ease, transform 0.2s ease;
    }

    .footer-link:hover {
        color: var(--signal);
        transform: translateX(4px);
    }

    .footer-bottom {
        margin-top: 32px;
        padding-top: 18px;
        border-top: 1px solid rgba(255, 255, 255, 0.12);
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 8px;
        font-size: 13px;
        color: #7f989f;
    }

    /* ---------- Mobile ---------- */

    @media (max-width: 768px) {
        .hero {
            padding: 28px 22px;
        }
        .hero-title {
            font-size: 26px;
        }
        .hero-subtitle {
            font-size: 15px;
        }
        .panel-title,
        .access-title {
            font-size: 21px;
        }
        .section {
            margin-top: 44px;
        }
        .section-title {
            font-size: 24px;
        }
        .steps {
            grid-template-columns: 1fr;
        }
        .footer-grid {
            grid-template-columns: 1fr;
        }
        .site-footer {
            padding: 30px 22px 18px 22px;
        }
    }

    @media (min-width: 769px) and (max-width: 1024px) {
        .steps {
            grid-template-columns: repeat(2, 1fr);
        }
        .footer-grid {
            grid-template-columns: 1fr 1fr;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation: none !important;
            transition: none !important;
        }
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "logged_in": False,
    "user": None,
    "token": None,
    "show_login_password": False,
    "show_signup_password": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def show_api_error(response):

    try:
        data = response.json()
        return data.get("detail", response.text)

    except Exception:
        return response.text


def logout():

    st.session_state.logged_in = False
    st.session_state.user = None
    st.session_state.token = None

    st.rerun()


# ==========================================
# ACCOUNT PAGE
# ==========================================

def account_page():

    # ======================================
    # ALREADY LOGGED IN
    # ======================================

    if st.session_state.logged_in:

        user = st.session_state.user or {}

        name_text = str(user.get("name", "User"))
        email_text = str(user.get("email", "-"))
        initial = escape(name_text.strip()[:1].upper() or "U")

        st.markdown(
            """
            <div class="page-title">ðŸ‘¤ Your Account</div>
            <div class="page-caption">Manage your Smart Return account.</div>
            """,
            unsafe_allow_html=True
        )

        st.success(
            f"Welcome back, {user.get('name', 'User')}!"
        )

        st.write("")

        col1, col2 = st.columns(2, gap="medium")

        with col1:
            st.metric(
                "Account Role",
                user.get("role", "customer").title()
            )

        with col2:
            st.metric(
                "Account Status",
                "Active"
            )

        st.write("")

        with st.container(border=True):

            st.markdown(
                f"""
                <div class="profile-head">
                    <div class="avatar">{initial}</div>
                    <div>
                        <div class="profile-name">{escape(name_text)}</div>
                        <div class="profile-email">{escape(email_text)}</div>
                    </div>
                </div>

                <div class="panel-heading">Account Information</div>

                <div class="info-row">
                    <span class="info-label">Name</span>
                    <span class="info-value">{escape(str(user.get("name", "-")))}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Email</span>
                    <span class="info-value">{escape(email_text)}</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.write("")

        if st.button(
            "ðŸšª Logout",
            use_container_width=True
        ):
            logout()

        return

    # ======================================
    # LOGIN PAGE STYLING (UI ONLY)
    # ======================================

    st.markdown(
        """
        <style>

        html { scroll-behavior: smooth; }

        header[data-testid="stHeader"] { display: none; }

        .stApp {
            background: linear-gradient(135deg, #e4f3f2 0%, #f7f1ea 55%, #fdeede 100%);
            overflow-x: hidden;
        }

        .block-container {
            padding-top: 0;
        }

        /* ---------- Top navigation ---------- */

        .topnav {
            margin-left: calc(50% - 50vw);
            margin-right: calc(50% - 50vw);
            margin-bottom: 36px;
            background: #ffffff;
            box-shadow: 0 2px 14px rgba(15, 42, 51, 0.08);
            animation: riseIn 0.5s ease both;
        }

        .topnav-inner {
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 24px;
            height: 70px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 24px;
        }

        .brand {
            font-size: 21px;
            font-weight: 800;
            color: var(--ink);
            white-space: nowrap;
        }

        .brand span { color: var(--brand); }

        .nav-links {
            display: flex;
            gap: 34px;
            flex: 1;
            margin-left: 40px;
        }

        .nav-links a, .nav-right a {
            position: relative;
            color: var(--ink);
            font-weight: 700;
            font-size: 14.5px;
            text-decoration: none;
            padding: 6px 0;
        }

        .nav-links a::after {
            content: "";
            position: absolute;
            left: 0;
            bottom: 0;
            height: 3px;
            width: 100%;
            border-radius: 2px;
            background: var(--signal);
            transform: scaleX(0);
            transform-origin: left;
            transition: transform 0.25s ease;
        }

        .nav-links a:hover::after { transform: scaleX(1); }

        .nav-right {
            display: flex;
            gap: 26px;
            align-items: center;
        }

        .nav-right .nav-item {
            display: flex;
            flex-direction: column;
            align-items: center;
            font-size: 12.5px;
            font-weight: 700;
            color: var(--ink);
            line-height: 1.3;
        }

        .nav-right .nav-item .ico { font-size: 18px; }

        /* ---------- Login card ---------- */

        [data-testid="stVerticalBlockBorderWrapper"] {
            box-shadow: 0 18px 50px rgba(15, 42, 51, 0.12);
            animation: riseIn 0.6s ease 0.1s both;
        }

        .login-banner {
            position: relative;
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            background: linear-gradient(120deg, #0f2a33 0%, #124a52 60%, #0e7c7b 100%);
            border-radius: var(--radius-md);
            padding: 26px 24px;
            margin-bottom: 26px;
            color: #fff;
        }

        .login-banner::after {
            content: "";
            position: absolute;
            right: -40px;
            bottom: -50px;
            width: 160px;
            height: 160px;
            border-radius: 50%;
            border: 26px solid rgba(242, 165, 65, 0.2);
            animation: floatRing 9s ease-in-out infinite;
        }

        .banner-title {
            font-size: 24px;
            font-weight: 800;
            line-height: 1.2;
            letter-spacing: -0.01em;
            margin-bottom: 6px;
        }

        .banner-text {
            font-size: 13.5px;
            line-height: 1.5;
            color: #c5d8dc;
            margin-bottom: 12px;
        }

        .banner-pill {
            display: inline-block;
            background: var(--signal);
            color: #3a2600;
            font-weight: 700;
            font-size: 12.5px;
            padding: 5px 13px;
            border-radius: 999px;
        }

        .banner-art {
            font-size: 62px;
            z-index: 1;
            animation: floatRing 6s ease-in-out infinite;
        }

        .login-heading {
            font-size: 26px;
            color: var(--ink);
            margin: 4px 0 4px 0;
        }

        .login-heading b { font-weight: 800; }

        .login-heading .or {
            font-size: 15px;
            font-weight: 500;
            color: var(--muted);
            margin: 0 4px;
        }

        .login-sub {
            font-size: 14px;
            color: var(--muted);
            margin-bottom: 14px;
        }

        .terms {
            font-size: 13.5px;
            line-height: 1.6;
            color: var(--ink-soft);
            margin: 6px 0 10px 0;
        }

        .terms b, .help-line b {
            color: var(--brand-dark);
            font-weight: 700;
        }

        .help-line {
            font-size: 13.5px;
            color: var(--ink-soft);
            margin-top: 14px;
        }

        .help-line a {
            color: var(--brand-dark);
            font-weight: 700;
            text-decoration: none;
        }

        .help-line a:hover { text-decoration: underline; }

        /* ---------- Why section ---------- */

        .grid-3 {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 18px;
            margin-bottom: 18px;
        }

        .grid-2 {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 10px 18px;
        }

        .grid-3 .feature-card:nth-child(2) { animation-delay: 0.12s; }
        .grid-3 .feature-card:nth-child(3) { animation-delay: 0.24s; }

        @media (max-width: 768px) {
            .nav-links { display: none; }
            .topnav-inner { padding: 0 16px; }
            .grid-3, .grid-2 { grid-template-columns: 1fr; }
            .banner-art { font-size: 44px; }
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    # ======================================
    # TOP NAVIGATION
    # ======================================

    st.markdown(
        """
        <div class="topnav" id="top">
        <div class="topnav-inner">
        <div class="brand">ðŸ“¦ Smart<span>Return</span></div>
        <div class="nav-links">
        <a href="#why">Features</a>
        <a href="#how-it-works">How it works</a>
        <a href="#faq">FAQ</a>
        <a href="#contact">Contact</a>
        </div>
        <div class="nav-right">
        <a class="nav-item" href="#faq"><span class="ico">ðŸ’¬</span>Help</a>
        <span class="nav-item"><span class="ico">ðŸ‘¤</span>Account</span>
        </div>
        </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ======================================
    # CENTERED LOGIN CARD
    # ======================================

    _left_gap, login_col, _right_gap = st.columns(
        [1, 1.3, 1],
        gap="large"
    )

    with login_col:

        with st.container(border=True):

            st.markdown(
                """
                <div class="login-banner">
                <div>
                <div class="banner-title">Return in minutes,<br>not days</div>
                <div class="banner-text">Returns, exchanges and AI product checks in one place.</div>
                <span class="banner-pill">Free customer account</span>
                </div>
                <div class="banner-art">ðŸ“¦</div>
                </div>
                <div class="login-heading"><b>Login</b> <span class="or">or</span> <b>Signup</b></div>
                <div class="login-sub">Access your SmartReturn account with your email.</div>
                """,
                unsafe_allow_html=True
            )

            login_tab, signup_tab = st.tabs([
                "ðŸ” Login",
                "ðŸ“ Sign Up"
            ])

            # ==================================
            # LOGIN TAB
            # ==================================

            with login_tab:

                email = st.text_input(
                    "Email Address",
                    placeholder="name@example.com",
                    key="login_email"
                )

                show_login_password = st.checkbox(
                    "Show password",
                    key="show_login_password"
                )

                password = st.text_input(
                    "Password",
                    type=(
                        "default"
                        if show_login_password
                        else "password"
                    ),
                    placeholder="Enter your password",
                    key="login_password"
                )

                st.markdown(
                    """
                    <div class="terms">By continuing, you agree to the
                    <b>Terms of Use</b> &amp; <b>Privacy Policy</b>.</div>
                    """,
                    unsafe_allow_html=True
                )

                if st.button(
                    "Login to Account",
                    use_container_width=True,
                    type="primary"
                ):

                    if not email.strip() or not password:

                        st.warning(
                            "Please enter your email and password."
                        )

                    else:

                        try:

                            with st.spinner(
                                "Verifying your account..."
                            ):

                                response = requests.post(
                                    f"{API_URL}/auth/login",
                                    json={
                                        "email": email.strip(),
                                        "password": password
                                    },
                                    timeout=15
                                )

                            if response.status_code == 200:

                                result = response.json()

                                st.session_state.logged_in = True

                                st.session_state.user = (
                                    result["user"]
                                )

                                st.session_state.token = (
                                    result["access_token"]
                                )

                                st.success(
                                    "Login successful!"
                                )

                                st.rerun()

                            else:

                                st.error(
                                    show_api_error(response)
                                )

                        except requests.exceptions.RequestException:

                            st.error(
                                "Backend server is not running. "
                                "Please start FastAPI."
                            )

                st.markdown(
                    '<div class="help-line">Have trouble logging in? '
                    '<a href="#faq">Get help</a></div>',
                    unsafe_allow_html=True
                )

            # ==================================
            # SIGNUP TAB
            # ==================================

            with signup_tab:

                name = st.text_input(
                    "Full Name",
                    placeholder="Enter your full name",
                    key="signup_name"
                )

                signup_email = st.text_input(
                    "Email Address",
                    placeholder="name@example.com",
                    key="signup_email"
                )

                show_signup_password = st.checkbox(
                    "Show password",
                    key="show_signup_password"
                )

                signup_password = st.text_input(
                    "Password",
                    type=(
                        "default"
                        if show_signup_password
                        else "password"
                    ),
                    placeholder="Minimum 8 characters",
                    key="signup_password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type=(
                        "default"
                        if show_signup_password
                        else "password"
                    ),
                    placeholder="Re-enter your password",
                    key="confirm_password"
                )

                st.markdown(
                    """
                    <div class="terms">By continuing, you agree to the
                    <b>Terms of Use</b> &amp; <b>Privacy Policy</b>.</div>
                    """,
                    unsafe_allow_html=True
                )

                if st.button(
                    "Create Customer Account",
                    use_container_width=True,
                    type="primary"
                ):

                    if (
                        not name.strip()
                        or not signup_email.strip()
                        or not signup_password
                        or not confirm_password
                    ):

                        st.warning(
                            "Please complete all required fields."
                        )

                    elif len(signup_password) < 8:

                        st.warning(
                            "Password must contain at least 8 characters."
                        )

                    elif signup_password != confirm_password:

                        st.error(
                            "Passwords do not match."
                        )

                    else:

                        try:

                            with st.spinner(
                                "Creating your account..."
                            ):

                                response = requests.post(
                                    f"{API_URL}/auth/signup",
                                    json={
                                        "name": name.strip(),
                                        "email": signup_email.strip(),
                                        "password": signup_password
                                    },
                                    timeout=15
                                )

                            if response.status_code in (200, 201):

                                st.success(
                                    "Account created successfully! "
                                    "Please login."
                                )

                            else:

                                st.error(
                                    show_api_error(response)
                                )

                        except requests.exceptions.RequestException:

                            st.error(
                                "Backend server is not running."
                            )

                st.markdown(
                    '<div class="help-line">Already have an account? '
                    'Switch to the <b>Login</b> tab.</div>',
                    unsafe_allow_html=True
                )

    # ======================================
    # WHY SMARTRETURN
    # ======================================

    features = [
        ("ðŸ›’", "Purchase Management", "Register and manage your products."),
        ("ðŸ”„", "Easy Returns", "Submit return and exchange requests."),
        ("ðŸ¤–", "AI Product Analysis", "Compare original and returned products."),
    ]

    features_html = "".join(
        f'<div class="feature-card"><div class="feature-icon">{icon}</div>'
        f'<div class="feature-title">{title}</div>'
        f'<div class="feature-description">{text}</div></div>'
        for icon, title, text in features
    )

    benefits = [
        "Simple purchase registration",
        "Easy return and exchange process",
        "Original product image storage",
        "AI-powered product inspection",
        "Transparent refund calculation",
        "Real-time request tracking"
    ]

    benefits_html = "".join(
        f'<div class="benefit"><span class="benefit-check">âœ“</span>{b}</div>'
        for b in benefits
    )

    st.markdown(
        f"""
        <div class="section" id="why">
        <div class="section-head">
        <div class="section-title">Why use SmartReturn?</div>
        <div class="section-sub">Manage your entire product return journey from one simple platform.</div>
        </div>
        <div class="grid-3">{features_html}</div>
        <div class="grid-2">{benefits_html}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ======================================
    # HOW IT WORKS
    # ======================================

    steps = [
        ("Register your purchase",
         "Add the product you bought and store its original images."),
        ("Request a return or exchange",
         "Choose the product, pick return or exchange, and submit your request."),
        ("AI inspects the product",
         "The returned item is compared with the original product images."),
        ("Get your refund",
         "See a clear refund calculation and track the request until it closes."),
    ]

    steps_html = "".join(
        f'<div class="step"><div class="step-num">{i}</div>'
        f'<div class="step-title">{title}</div>'
        f'<div class="step-text">{text}</div></div>'
        for i, (title, text) in enumerate(steps, start=1)
    )

    st.markdown(
        f"""
        <div class="section" id="how-it-works">
        <div class="section-head">
        <div class="section-title">How SmartReturn works</div>
        <div class="section-sub">From purchase to refund in four simple steps.</div>
        </div>
        <div class="steps">{steps_html}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ======================================
    # FAQ
    # ======================================

    faqs = [
        ("How do I get started?",
         "Create a customer account from the Sign Up tab above, then log in. "
         "You can register your purchases from the Customer Portal."),
        ("How do I return or exchange a product?",
         "Open the Customer Portal, select the purchase you want to return, "
         "and submit a return or exchange request."),
        ("What is AI product analysis?",
         "When a product is returned, SmartReturn compares it with the original "
         "images you stored at purchase time to help check its condition."),
        ("How is my refund calculated?",
         "The refund amount is calculated for each request and shown to you, "
         "so you can see how the final amount was decided."),
        ("Can I track my request?",
         "Yes. Every return or exchange request can be tracked from your "
         "Customer Portal until it is completed."),
    ]

    faq_html = "".join(
        f'<details><summary>{q}</summary><div class="answer">{a}</div></details>'
        for q, a in faqs
    )

    st.markdown(
        f"""
        <div class="section" id="faq">
        <div class="section-head">
        <div class="section-title">Frequently asked questions</div>
        <div class="section-sub">Quick answers to common questions.</div>
        </div>
        <div class="faq">{faq_html}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ======================================
    # CALL TO ACTION
    # ======================================

    st.markdown(
        """
        <div class="cta">
        <div class="cta-title">Ready to simplify your returns?</div>
        <div class="cta-text">
        Create your free customer account above and manage every purchase,
        return and exchange in one place.
        </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ======================================
    # FOOTER
    # ======================================

    st.markdown(
        """
        <div class="site-footer" id="contact">
        <div class="footer-grid">
        <div>
        <div class="footer-brand">ðŸ“¦ SmartReturn</div>
        <div class="footer-about">
        A smarter and simpler way to manage product purchases,
        returns and exchanges.
        </div>
        </div>
        <div>
        <div class="footer-col-title">Platform</div>
        <span class="footer-link">Purchase Management</span>
        <span class="footer-link">Easy Returns</span>
        <span class="footer-link">AI Product Analysis</span>
        <span class="footer-link">Request Tracking</span>
        </div>
        <div>
        <div class="footer-col-title">Support</div>
        <span class="footer-link">How it works</span>
        <span class="footer-link">FAQ</span>
        <span class="footer-link">Return policy</span>
        <span class="footer-link">Privacy policy</span>
        </div>
        <div>
        <div class="footer-col-title">Contact</div>
        <a class="footer-link" href="mailto:support@smartreturn.com">support@smartreturn.com</a>
        <span class="footer-link">+91 00000 00000</span>
        <span class="footer-link">Mon to Sat, 10 AM to 6 PM</span>
        </div>
        </div>
        <div class="footer-bottom">
        <span>Â© 2026 SmartReturn | Smart Product Return Management</span>
        <span>Made for easier returns</span>
        </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# STREAMLIT NAVIGATION
# ==========================================

account = st.Page(
    account_page,
    title="Account",
    
)


if not st.session_state.logged_in:

    navigation = st.navigation([
        account
    ])

else:

    user = st.session_state.user or {}

    user_role = str(user.get("role", "")).strip().lower()

    if user_role == "admin":

        admin_page = st.Page(
            "pages/1_Admin.py",
            title="Admin Dashboard",
            icon=":material/build:",
            default=True
        )

        navigation = st.navigation([
            admin_page,
            account
        ])

    elif user_role == "customer":

        customer_page = st.Page(
            "pages/2_Customer.py",
            title="Customer Portal",
            default=True
        )

        navigation = st.navigation([
            customer_page,
            account
        ])

    else:

        st.error("Invalid user role.")

        navigation = st.navigation([
            account
        ])


# ==========================================
# RUN APPLICATION
# ==========================================

navigation.run()







