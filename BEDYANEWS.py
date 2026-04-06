import base64
from datetime import datetime
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
import re
import time
from urllib.error import URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen

BASE_DIR = Path(__file__).resolve().parent
LOGO_PATHS = [
    BASE_DIR / "site_logo.png.jpeg",
    BASE_DIR / "site_logo.png",
    BASE_DIR / "site_logo.jpg",
    BASE_DIR / "site_logo.jpeg",
    BASE_DIR / "site_logo.webp",
    BASE_DIR / "assets" / "site_logo.png",
    BASE_DIR / "assets" / "site_logo.jpg",
    BASE_DIR / "assets" / "site_logo.jpeg",
    BASE_DIR / "assets" / "site_logo.webp",
    BASE_DIR / "assets" / "bedia_logo.svg",
]
VIDEO_PATHS = [
    BASE_DIR / "assets" / "intro.mp4",
    BASE_DIR / "assets" / "intro.webm",
    BASE_DIR / "assets" / "login_intro.mp4",
    BASE_DIR / "assets" / "login_intro.webm",
    BASE_DIR / "intro.mp4",
    BASE_DIR / "intro.webm",
    BASE_DIR / "login_intro.mp4",
    BASE_DIR / "login_intro.webm",
    BASE_DIR / "login_intro..mp4",
]

AUDIO_PATHS = [
    BASE_DIR / "assets" / "intro_audio.mp3",
    BASE_DIR / "assets" / "intro_audio.wav",
    BASE_DIR / "assets" / "intro_audio.ogg",
    BASE_DIR / "intro_audio.mp3",
    BASE_DIR / "intro_audio.wav",
    BASE_DIR / "intro_audio.ogg",
]

DIRECTOR_PHOTO_PATHS = [
    BASE_DIR / "father.jpg.jpeg",
    BASE_DIR / "father.jpg",
    BASE_DIR / "father.jpeg",
    BASE_DIR / "father.png",
    BASE_DIR / "assets" / "father.jpg.jpeg",
    BASE_DIR / "assets" / "father.jpg",
    BASE_DIR / "assets" / "father.jpeg",
    BASE_DIR / "assets" / "father.png",
]

AL_JAZEERA_LIVE_CHANNEL_ID = "UCfiwzLy-8yKzIbsmZTzxDgw"
AL_JAZEERA_LIVE_EMBED_URL = (
    "https://www.youtube.com/embed/live_stream"
    f"?channel={AL_JAZEERA_LIVE_CHANNEL_ID}"
    "&autoplay=1"
    "&mute=1"
    "&controls=0"
    "&disablekb=1"
    "&fs=0"
    "&playsinline=1"
    "&rel=0"
    "&iv_load_policy=3"
)
AL_JAZEERA_LIVE_WATCH_URL = "https://www.aljazeera.net/video/live"
AL_JAZEERA_HOME_URL = "https://www.aljazeera.net/"
PALESTINE_LIVE_CHANNELS = [
    {
        "name": "الجزيرة الإخبارية",
        "focus": "تغطية إخبارية عربية شاملة مع متابعة مستمرة لفلسطين",
        "url": "https://www.aljazeera.net/video/live",
    },
    {
        "name": "الجزيرة مباشر",
        "focus": "بث حي مباشر للمؤتمرات والأحداث الميدانية",
        "url": "https://www.youtube.com/@aljazeeramubasher/live",
    },
    {
        "name": "تلفزيون فلسطين",
        "focus": "القناة الرسمية الفلسطينية عبر موقع الهيئة العامة للإذاعة والتلفزيون",
        "url": "https://www.pbc.ps/",
    },
    {
        "name": "فلسطين مباشر",
        "focus": "بث مباشر فلسطيني عبر منصة الهيئة الرسمية",
        "url": "https://www.pbc.ps/",
    },
    {
        "name": "قناة مساواة",
        "focus": "محتوى فلسطيني متنوع وتغطيات محلية عبر المنصة الرسمية",
        "url": "https://www.pbc.ps/",
    },
    {
        "name": "فضائية الكوفية",
        "focus": "قناة فلسطينية إخبارية تركّز على الشأن الفلسطيني",
        "url": "https://www.alkofiya.tv/ar/live",
    },
]

import streamlit as st
import streamlit.components.v1 as components


st.set_page_config(
    page_title="بديا الإعلامية",
    page_icon=str(LOGO_PATHS[0]),
    layout="wide",
    initial_sidebar_state="expanded",
)

USERS = {
    "bedia_viewer": {"password": "1111", "role": "viewer", "label": "مستخدم متابعة"},
    "bedia_editor": {"password": "1234", "role": "editor", "label": "محرر"},
    "newsroom_admin": {"password": "2026", "role": "admin", "label": "مدير غرفة الأخبار"},
}

ROLE_PAGES = {
    "viewer": ["الرئيسية", "البث المباشر", "الأخبار", "الأرشيف"],
    "editor": ["الرئيسية", "البث المباشر", "الأخبار", "الأرشيف"],
    "admin": ["الرئيسية", "البث المباشر", "الأخبار", "المحررون", "الأرشيف"],
}

DEFAULT_NEWS = [
    {
        "id": 1,
        "title": "بديا الإعلامية تطلق غرفة أخبار رقمية بحلة جديدة",
        "category": "رئيسي",
        "priority": "عاجل",
        "summary": "واجهة حديثة تجمع الأخبار العاجلة، إدارة المحتوى، ومتابعة النشرات داخل لوحة واحدة أنيقة.",
        "time": "منذ 12 دقيقة",
        "author": "هيئة التحرير",
        "status": "منشور",
        "archived": False,
    },
    {
        "id": 2,
        "title": "توسعة قسم التحليلات لعرض قراءة أعمق للمشهد اليومي",
        "category": "تحليلات",
        "priority": "مهم",
        "summary": "قسم مخصص للملفات المعمقة والقراءات السريعة لدعم المحررين وصناع القرار داخل المؤسسة.",
        "time": "منذ 25 دقيقة",
        "author": "قسم التحليلات",
        "status": "منشور",
        "archived": False,
    },
    {
        "id": 3,
        "title": "نظام تغطيات مباشر يربط المراسلين مع غرفة التحرير",
        "category": "تغطيات",
        "priority": "حصري",
        "summary": "تدفق معلومات سريع للميدان مع مؤشرات حالة تساعد على متابعة البث والتحديثات لحظة بلحظة.",
        "time": "منذ 40 دقيقة",
        "author": "فريق الميدان",
        "status": "منشور",
        "archived": False,
    },
    {
        "id": 4,
        "title": "أرشيف الوسائط أصبح جاهزًا لرفع الصور والتقارير الخاصة",
        "category": "وسائط",
        "priority": "جديد",
        "summary": "تنظيم مكتبة المحتوى داخل بطاقات واضحة وقابلة للتوسع لاحقًا إلى نظام إدارة ملفات كامل.",
        "time": "منذ ساعة",
        "author": "إدارة المحتوى",
        "status": "أرشيف",
        "archived": True,
    },
]

DEFAULT_SCHEDULE = [
    ("08:00", "نشرة الصباح", "جاهزة للبث"),
    ("10:30", "مؤتمر صحفي", "قيد المتابعة"),
    ("13:00", "موجز منتصف اليوم", "قيد التحرير"),
    ("18:00", "حصاد المساء", "مجدول"),
]

SECTION_COLORS = {
    "رئيسي": "#ffffff",
    "تحليلات": "#f3f4f6",
    "تغطيات": "#e5e7eb",
    "وسائط": "#d1d5db",
    "اقتصاد": "#f9fafb",
    "رياضة": "#e5e7eb",
}


@st.cache_resource
def get_visitor_counter() -> dict[str, int]:
    return {"count": 0}


def initialize_state() -> None:
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
    if "username" not in st.session_state:
        st.session_state.username = ""
    if "role" not in st.session_state:
        st.session_state.role = "viewer"
    if "channel_name" not in st.session_state:
        st.session_state.channel_name = "بديا الإعلامية"
    if "hero_note" not in st.session_state:
        st.session_state.hero_note = "منصة أخبار محلية عن مدينة بديا ومحافظات الوطن"
    if "news_items" not in st.session_state:
        st.session_state.news_items = [item.copy() for item in DEFAULT_NEWS]
    if "next_news_id" not in st.session_state:
        st.session_state.next_news_id = len(DEFAULT_NEWS) + 1
    if "active_page" not in st.session_state:
        st.session_state.active_page = "الرئيسية"
    if "show_intro" not in st.session_state:
        st.session_state.show_intro = True
    if "editing_news_id" not in st.session_state:
        st.session_state.editing_news_id = None
    if "visitor_registered" not in st.session_state:
        counter = get_visitor_counter()
        counter["count"] += 7
        st.session_state.visitor_registered = True


def render_styles() -> None:
    logo_data_uri = build_logo_data_uri()
    background_logo = (
        f"url('{logo_data_uri}')" if logo_data_uri else "none"
    )
    styles_html = """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&display=swap');
        html, body, [class*="css"] { font-family: 'Cairo', sans-serif; }
        .stApp {
            background:
                __BACKGROUND_LOGO__ center 34% / 760px no-repeat,
                radial-gradient(circle at 18% 22%, rgba(239,68,68,0.06), transparent 20%),
                radial-gradient(circle at 82% 78%, rgba(148,163,184,0.08), transparent 18%),
                radial-gradient(circle at top left, rgba(255,255,255,0.85), transparent 28%),
                radial-gradient(circle at top right, rgba(248,250,252,0.92), transparent 22%),
                linear-gradient(135deg, #ffffff 0%, #f8fafc 35%, #eef2f7 100%);
            color: #0f172a;
            background-blend-mode: soft-light, soft-light, soft-light, normal, normal, normal;
        }
        .stApp::before {
            content: "";
            position: fixed;
            inset: 0;
            background:
                radial-gradient(circle at center, rgba(239,68,68,0.22) 0%, rgba(239,68,68,0.12) 20%, rgba(239,68,68,0.04) 36%, transparent 56%),
                __BACKGROUND_LOGO__ center 34% / 980px no-repeat;
            opacity: 0.9;
            filter: saturate(1.2) contrast(1.08) drop-shadow(0 0 26px rgba(239,68,68,0.34)) drop-shadow(0 0 72px rgba(239,68,68,0.24));
            pointer-events: none;
            z-index: 0;
            animation: backgroundLogoFloat 7.5s ease-in-out infinite;
        }
        .stApp::after {
            content: "";
            position: fixed;
            inset: 0;
            pointer-events: none;
            z-index: 0;
            background:
                linear-gradient(90deg, transparent 0%, rgba(239,68,68,0.04) 48%, transparent 100%),
                repeating-linear-gradient(
                    135deg,
                    rgba(148,163,184,0.00) 0px,
                    rgba(148,163,184,0.00) 28px,
                    rgba(148,163,184,0.05) 29px,
                    rgba(148,163,184,0.00) 30px
                );
            opacity: 0.25;
        }
        .block-container {
            position: relative;
            z-index: 1;
            padding-top: 1.2rem;
            padding-bottom: 2rem;
            max-width: 1380px;
        }
        [data-testid="stHeader"], [data-testid="stToolbar"] { background: transparent; }
        [data-testid="stSidebar"] {
            background: #05070b;
            border-left: 1px solid rgba(255,255,255,0.08);
            position: relative;
            z-index: 2;
        }
        [data-testid="stSidebar"] * { color: #f8fafc; }
        .topbar, .glass-card, .metric-card, .news-card, .archive-card, .role-card, .footer-box {
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 24px;
            background: #05070b;
            box-shadow:
                0 18px 50px rgba(0,0,0,0.28),
                0 0 0 1px rgba(255,255,255,0.03);
        }
        .topbar::after, .glass-card::after, .metric-card::after, .news-card::after, .archive-card::after, .role-card::after, .footer-box::after {
            content: "";
            position: absolute;
            inset: 0;
            border-radius: inherit;
            pointer-events: none;
            background:
                radial-gradient(circle at top right, rgba(255,255,255,0.06), transparent 24%),
                linear-gradient(180deg, rgba(255,255,255,0.03), transparent 18%);
            opacity: 1;
        }
        .topbar {
            position: relative;
            display: flex; justify-content: space-between; align-items: center; gap: 18px;
            padding: 18px 24px; margin-bottom: 20px; backdrop-filter: blur(18px);
        }
        .stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"] > div, .stMultiSelect [data-baseweb="select"] > div {
            background: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid rgba(15,23,42,0.12) !important;
        }
        .stButton button, .stFormSubmitButton button {
            background: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid rgba(15,23,42,0.12) !important;
            box-shadow: 0 10px 24px rgba(15,23,42,0.06);
        }
        .stButton button:hover, .stFormSubmitButton button:hover {
            border-color: rgba(220,38,38,0.35) !important;
            color: #b91c1c !important;
        }
        .brand-wrap { display: flex; align-items: center; gap: 16px; }
    """
    st.markdown(
        styles_html.replace("__BACKGROUND_LOGO__", background_logo) + """
        .brand-logo-shell {
            position: relative;
            width: 74px;
            height: 74px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 22px;
            background: linear-gradient(180deg, rgba(255,255,255,0.10), rgba(255,255,255,0.04));
            border: 1px solid rgba(255,255,255,0.10);
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.10);
            overflow: visible;
            animation: logoRiseIn 1s ease-out both;
        }
        .brand-logo-shell::before {
            content: "";
            position: absolute;
            inset: -10px;
            border-radius: 28px;
            background: radial-gradient(circle, rgba(27,194,255,0.22) 0%, rgba(27,194,255,0.10) 36%, transparent 72%);
            filter: blur(10px);
            z-index: 0;
            animation: haloPulse 4.8s ease-in-out infinite;
            box-shadow: 0 0 24px rgba(34,197,94,0.18);
        }
        .brand-logo {
            position: relative;
            z-index: 1;
            width: 58px;
            height: 58px;
            border-radius: 16px;
            object-fit: contain;
            background: rgba(255,255,255,0.05);
            padding: 4px;
            animation: logoDrift 5.2s ease-in-out infinite;
        }
        .brand-title { font-size: 30px; font-weight: 900; margin: 0; color: #ffffff; }
        .brand-sub { margin: 0; color: #cbd5e1; font-size: 14px; }
        .nav { display: flex; gap: 10px; flex-wrap: wrap; justify-content: flex-end; }
        .nav-pill, .news-tag, .role-badge {
            padding: 8px 12px; border-radius: 999px; font-size: 13px;
            background: #111827; border: 1px solid rgba(255,255,255,0.10); color: #f8fafc;
        }
        .news-priority {
            padding: 8px 12px;
            border-radius: 999px;
            font-size: 13px;
            font-weight: 800;
            border: 1px solid rgba(15,23,42,0.10);
        }
        .news-priority.neutral {
            background: #111827;
            color: #f8fafc;
        }
        .news-priority.urgent {
            background: #dc2626;
            color: #ffffff;
            border-color: #dc2626;
            box-shadow: 0 10px 24px rgba(220,38,38,0.18);
        }
        .hero {
            position: relative; overflow: hidden; padding: 0; min-height: 520px; border-radius: 34px;
            background:
                radial-gradient(circle at 78% 18%, rgba(239,68,68,0.08), transparent 18%),
                radial-gradient(circle at top left, rgba(255,255,255,0.04), transparent 26%),
                linear-gradient(135deg, rgba(0,0,0,0.98), rgba(10,10,10,0.96));
            border: 1px solid rgba(255,255,255,0.07);
            box-shadow: 0 24px 80px rgba(0,0,0,0.28); margin-bottom: 22px;
        }
        .hero-content {
            position: absolute;
            right: 0;
            left: 0;
            bottom: 0;
            max-width: 820px;
            z-index: 5;
            padding: 38px;
            margin: 26px;
            border-radius: 30px;
            background: linear-gradient(180deg, rgba(5,12,23,0.28), rgba(5,12,23,0.68));
            border: 1px solid rgba(255,255,255,0.10);
            backdrop-filter: blur(14px);
            box-shadow: 0 24px 50px rgba(0,0,0,0.24);
            animation: heroFloatIn 1.15s ease-out both;
        }
        .eyebrow, .hero-btn { display: inline-block; padding: 10px 16px; border-radius: 999px; }
        .eyebrow {
            background: rgba(255,255,255,0.10);
            color: #ffffff;
            margin-bottom: 18px;
            animation: heroFloatIn 1s ease-out both;
            animation-delay: 0.1s;
        }
        .hero h1 {
            margin: 0 0 14px 0;
            font-size: 72px;
            line-height: 1.05;
            font-weight: 900;
            color: white;
            animation: heroFloatIn 1.1s ease-out both;
            animation-delay: 0.2s;
        }
        .hero h1 span { color: #ef4444; }
        .hero p {
            font-size: 21px;
            line-height: 1.9;
            color: rgba(255,255,255,0.92);
            max-width: 650px;
            margin-bottom: 24px;
            animation: heroFloatIn 1.2s ease-out both;
            animation-delay: 0.35s;
        }
        .hero-actions { display: flex; gap: 14px; flex-wrap: wrap; }
        .hero-btn {
            position: relative;
            overflow: hidden;
            padding: 14px 22px;
            font-weight: 800;
            letter-spacing: 0.2px;
            box-shadow: 0 14px 35px rgba(0,0,0,0.18);
            animation: heroFloatIn 1.25s ease-out both;
            animation-delay: 0.48s;
        }
        .hero-btn::before {
            content: "";
            position: absolute;
            inset: 0;
            background: linear-gradient(120deg, rgba(255,255,255,0.18), transparent 42%, rgba(255,255,255,0.08));
            opacity: 0.9;
            pointer-events: none;
        }
        .hero-btn.primary {
            background: linear-gradient(135deg, rgba(255,255,255,0.30), rgba(255,255,255,0.14) 55%, rgba(255,255,255,0.22) 100%);
            color: white;
            border: 1px solid rgba(255,255,255,0.20);
        }
        .hero-btn.secondary {
            background: rgba(255,255,255,0.10);
            color: white;
            border: 1px solid rgba(255,255,255,0.14);
            backdrop-filter: blur(12px);
        }
        .video-shell {
            height: 100%;
            min-height: 520px;
            border-radius: 34px;
            overflow: hidden;
            background:
                linear-gradient(180deg, rgba(255,255,255,0.05), rgba(255,255,255,0.02));
            display: flex;
            align-items: center;
            justify-content: center;
            position: relative;
        }
        .intro-video {
            width: 100%;
            height: 100%;
            min-height: 520px;
            object-fit: cover;
            object-position: center 96%;
            display: block;
            background: #050b14;
            transform: scale(1.1);
            filter: saturate(1.05) contrast(1.04) brightness(0.56);
        }
        .video-shell::before {
            content: "";
            position: absolute;
            inset: 0;
            background:
                radial-gradient(circle at 18% 16%, rgba(34,197,94,0.12), transparent 22%),
                linear-gradient(180deg, rgba(4,10,20,0.18) 0%, rgba(4,10,20,0.18) 25%, rgba(4,10,20,0.76) 100%),
                linear-gradient(90deg, rgba(4,10,20,0.60) 0%, rgba(4,10,20,0.18) 48%, rgba(4,10,20,0.32) 100%),
                radial-gradient(circle at 20% 20%, rgba(23,182,255,0.14), transparent 26%),
                radial-gradient(circle at 80% 85%, rgba(255,255,255,0.06), transparent 24%);
            pointer-events: none;
            z-index: 2;
        }
        .video-shell::after {
            content: "";
            position: absolute;
            inset: 18px;
            border-radius: 28px;
            border: 1px solid rgba(255,255,255,0.10);
            background: linear-gradient(180deg, rgba(255,255,255,0.03), rgba(255,255,255,0.01));
            pointer-events: none;
            z-index: 3;
        }
        .video-placeholder {
            text-align: center; padding: 30px; color: #cce6f8; line-height: 1.9;
        }
        .video-placeholder strong { display: block; color: white; font-size: 22px; margin-bottom: 12px; }
        .video-badge {
            position: absolute;
            top: 18px;
            right: 18px;
            z-index: 4;
            padding: 10px 14px;
            border-radius: 999px;
            background: rgba(4,10,20,0.34);
            border: 1px solid rgba(255,255,255,0.10);
            color: #f2f8ff;
            backdrop-filter: blur(10px);
            font-size: 13px;
            font-weight: 700;
        }
        .intro-overlay {
            position: fixed;
            inset: 0;
            z-index: 9999;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 0;
            background:
                radial-gradient(circle at 20% 18%, rgba(239,68,68,0.26), transparent 22%),
                radial-gradient(circle at 80% 82%, rgba(220,38,38,0.24), transparent 24%),
                radial-gradient(circle at center, rgba(127,29,29,0.22), transparent 34%),
                linear-gradient(135deg, #2b060c 0%, #5a0b16 48%, #7f1d1d 100%);
            animation: introBackdropPulse 6.5s ease-in-out infinite;
        }
        .intro-overlay::before {
            content: "";
            position: absolute;
            inset: 0;
            background:
                linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.05) 48%, transparent 100%),
                repeating-linear-gradient(
                    180deg,
                    rgba(255,255,255,0.00) 0px,
                    rgba(255,255,255,0.00) 46px,
                    rgba(255,255,255,0.02) 47px,
                    rgba(255,255,255,0.00) 48px
                );
            pointer-events: none;
            opacity: 0.22;
        }
        .intro-card {
            width: min(920px, 100%);
            padding: 34px;
            border-radius: 34px;
            background: linear-gradient(180deg, rgba(92,18,28,0.88), rgba(49,8,15,0.94));
            border: 1px solid rgba(248,113,113,0.24);
            box-shadow: 0 28px 90px rgba(35,7,12,0.42), 0 0 40px rgba(185,28,28,0.18);
            text-align: center;
            backdrop-filter: blur(18px);
            animation: introReveal 0.9s ease-out both, introCardFloat 5.2s ease-in-out infinite;
            position: relative;
            overflow: hidden;
        }
        .intro-card::before {
            content: "";
            position: absolute;
            inset: 0;
            background:
                linear-gradient(120deg, transparent 0%, rgba(255,255,255,0.08) 32%, transparent 58%),
                radial-gradient(circle at 12% 18%, rgba(248,113,113,0.18), transparent 22%);
            pointer-events: none;
            animation: sheenSweep 6s linear infinite;
        }
        .intro-video-wrap {
            position: relative;
            width: 100%;
            height: 240px;
            margin-bottom: 22px;
            border-radius: 28px;
            overflow: hidden;
            border: 1px solid rgba(255,255,255,0.10);
            background: linear-gradient(180deg, rgba(255,255,255,0.04), rgba(255,255,255,0.02));
        }
        .intro-video-wrap::before {
            content: "";
            position: absolute;
            inset: 0;
            background:
                linear-gradient(180deg, rgba(4,10,20,0.22), rgba(4,10,20,0.55)),
                radial-gradient(circle at 18% 20%, rgba(31,195,255,0.16), transparent 24%);
            z-index: 1;
            pointer-events: none;
        }
        .intro-video {
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: center 85%;
            display: block;
            filter: brightness(0.62) saturate(1.06) contrast(1.03);
            transform: scale(1.05);
        }
        .intro-logo-shell {
            position: relative;
            width: 180px;
            height: 180px;
            margin: 0 auto 22px auto;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 40px;
            background: linear-gradient(180deg, rgba(255,255,255,0.10), rgba(255,255,255,0.04));
            border: 1px solid rgba(255,255,255,0.12);
            box-shadow:
                inset 0 1px 0 rgba(255,255,255,0.12),
                0 24px 50px rgba(0,0,0,0.22);
            animation: logoRiseIn 1.05s ease-out both;
        }
        .intro-logo-shell::before {
            content: "";
            position: absolute;
            inset: -18px;
            border-radius: 52px;
            background: radial-gradient(circle, rgba(27,194,255,0.30) 0%, rgba(27,194,255,0.14) 42%, transparent 74%);
            filter: blur(16px);
            z-index: 0;
            animation: haloPulse 5.2s ease-in-out infinite;
        }
        .intro-logo-shell::after {
            content: "";
            position: absolute;
            inset: 10px;
            border-radius: 28px;
            border: 1px solid rgba(255,255,255,0.10);
            background: linear-gradient(180deg, rgba(255,255,255,0.03), rgba(255,255,255,0.01));
            z-index: 0;
        }
        .intro-logo {
            position: relative;
            z-index: 1;
            width: 126px;
            height: 126px;
            object-fit: contain;
            filter: drop-shadow(0 18px 36px rgba(24,184,255,0.20));
            animation: logoDrift 5.6s ease-in-out infinite;
        }
        .intro-title {
            font-size: 56px;
            font-weight: 900;
            color: white;
            margin-bottom: 14px;
            line-height: 1.1;
            animation: heroFloatIn 1s ease-out both;
        }
        .intro-title span { color: #1fc3ff; }
        .intro-text {
            max-width: 650px;
            margin: 0 auto 22px auto;
            color: #d4e8f9;
            line-height: 1.9;
            font-size: 20px;
            animation: heroFloatIn 1.12s ease-out both;
        }
        .intro-kicker {
            display: inline-flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 18px;
            padding: 10px 16px;
            border-radius: 999px;
            background: rgba(127,29,29,0.52);
            border: 1px solid rgba(248,113,113,0.26);
            color: #fee2e2;
            font-size: 13px;
            font-weight: 700;
            animation: heroFloatIn 0.9s ease-out both, haloPulse 4.2s ease-in-out infinite;
        }
        .intro-divider {
            width: 120px;
            height: 3px;
            margin: 0 auto 22px auto;
            border-radius: 999px;
            background: linear-gradient(90deg, transparent, rgba(248,113,113,0.95), transparent);
            box-shadow: 0 0 24px rgba(248,113,113,0.34);
            animation: haloPulse 4.6s ease-in-out infinite;
        }
        .intro-progress {
            width: min(320px, 100%);
            height: 6px;
            margin: 20px auto 0 auto;
            border-radius: 999px;
            background: rgba(255,255,255,0.08);
            overflow: hidden;
            border: 1px solid rgba(255,255,255,0.06);
        }
        .intro-progress-bar {
            width: 0%;
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, #19beff, #63ddff, #19beff);
            box-shadow: 0 0 22px rgba(25,190,255,0.28);
            animation: introProgress 3.8s linear forwards;
        }
        @keyframes heroFloatIn {
            0% { opacity: 0; transform: translateY(22px) scale(0.98); }
            100% { opacity: 1; transform: translateY(0) scale(1); }
        }
        @keyframes introReveal {
            0% { opacity: 0; transform: scale(0.96) translateY(16px); }
            100% { opacity: 1; transform: scale(1) translateY(0); }
        }
        @keyframes introBackdropPulse {
            0% { filter: saturate(1) brightness(1); }
            50% { filter: saturate(1.08) brightness(1.05); }
            100% { filter: saturate(1) brightness(1); }
        }
        @keyframes introCardFloat {
            0% { transform: translateY(0px) scale(1); }
            50% { transform: translateY(-8px) scale(1.01); }
            100% { transform: translateY(0px) scale(1); }
        }
        @keyframes logoRiseIn {
            0% { opacity: 0; transform: translateY(16px) scale(0.94); }
            100% { opacity: 1; transform: translateY(0) scale(1); }
        }
        @keyframes haloPulse {
            0% { opacity: 0.72; transform: scale(0.97); }
            50% { opacity: 1; transform: scale(1.03); }
            100% { opacity: 0.72; transform: scale(0.97); }
        }
        @keyframes logoDrift {
            0% { transform: translateY(0px); }
            50% { transform: translateY(-4px); }
            100% { transform: translateY(0px); }
        }
        @keyframes backgroundLogoFloat {
            0% { transform: translate3d(0px, 0px, 0) scale(1); opacity: 0.82; }
            25% { transform: translate3d(18px, -10px, 0) scale(1.03); opacity: 0.92; }
            50% { transform: translate3d(0px, -18px, 0) scale(1.05); opacity: 1; }
            75% { transform: translate3d(-16px, -8px, 0) scale(1.02); opacity: 0.9; }
            100% { transform: translate3d(0px, 0px, 0) scale(1); opacity: 0.82; }
        }
        @keyframes sheenSweep {
            0% { transform: translateX(-18%); opacity: 0.18; }
            50% { transform: translateX(8%); opacity: 0.32; }
            100% { transform: translateX(18%); opacity: 0.18; }
        }
        @keyframes introProgress {
            0% { width: 0%; }
            100% { width: 100%; }
        }
        .glass-card, .metric-card, .news-card, .archive-card, .role-card, .footer-box { padding: 22px; }
        .section-title { font-size: 26px; font-weight: 900; margin-bottom: 12px; color: #ffffff; }
        .section-sub { color: #cbd5e1; font-size: 15px; margin-bottom: 18px; }
        .metric-label { color: #cbd5e1; font-size: 14px; margin-bottom: 10px; }
        .metric-value { color: #ffffff; font-size: 34px; font-weight: 900; margin-bottom: 10px; }
        .metric-delta, .news-time { color: #cbd5e1; font-size: 13px; font-weight: 700; }
        .news-top {
            display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap;
        }
        .news-title { font-size: 24px; font-weight: 800; margin: 12px 0; color: #ffffff; line-height: 1.5; }
        .news-text, .role-text { color: #e2e8f0; line-height: 1.9; font-size: 15px; }
        .list-item {
            color: #ef4444;
            line-height: 2;
            font-size: 18px;
            font-weight: 900;
            letter-spacing: 0.15px;
            padding: 14px 0;
            border-bottom: 1px solid rgba(255,255,255,0.08);
            text-shadow: 0 1px 0 rgba(255,255,255,0.04);
        }
        .chip-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
        .chip-card { padding: 18px; border-radius: 22px; background: #111827; border: 1px solid rgba(255,255,255,0.08); }
        .chip-name { color: #ffffff; font-size: 18px; font-weight: 800; margin-bottom: 6px; }
        .chip-count { color: #cbd5e1; font-size: 14px; }
        .timeline-strip {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0;
            overflow: hidden;
            border-radius: 24px;
            border: 1px solid rgba(255,255,255,0.08);
            background: #05070b;
        }
        .timeline-item {
            font-family: 'Cairo', sans-serif;
            padding: 18px 16px;
            min-height: 118px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            text-align: center;
            border-left: 1px solid rgba(255,255,255,0.08);
        }
        .timeline-item:last-child {
            border-left: 0;
        }
        .timeline-status {
            color: #f87171;
            font-size: 14px;
            font-weight: 800;
            margin-bottom: 8px;
        }
        .timeline-time {
            color: #ef4444;
            font-weight: 900;
            font-size: 22px;
            margin-bottom: 10px;
        }
        .timeline-title {
            color: #ffffff;
            font-weight: 900;
            font-size: 18px;
            line-height: 1.5;
        }
        @media (max-width: 980px) {
            .timeline-strip {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
            .timeline-item:nth-child(2n) {
                border-left: 0;
            }
        }
        .role-name { color: #ffffff; font-weight: 800; }
        .footer-box { margin-top: 22px; text-align: center; background: #05070b; }
        .premium-shell {
            display: grid;
            grid-template-columns: minmax(0, 1.45fr) minmax(320px, 0.85fr);
            gap: 18px;
            margin-top: 22px;
            margin-bottom: 22px;
        }
        .aj-panel {
            position: relative;
            overflow: hidden;
            padding: 26px;
            border-radius: 30px;
            border: 1px solid rgba(255,255,255,0.08);
            background:
                radial-gradient(circle at top left, rgba(23,182,255,0.18), transparent 24%),
                linear-gradient(180deg, rgba(8,18,33,0.90), rgba(7,14,27,0.96));
            box-shadow: 0 22px 60px rgba(0,0,0,0.22);
        }
        .aj-panel::before {
            content: "";
            position: absolute;
            inset: 0;
            background:
                linear-gradient(120deg, transparent 0%, rgba(255,255,255,0.05) 24%, transparent 44%),
                radial-gradient(circle at 80% 20%, rgba(248,193,92,0.11), transparent 18%);
            pointer-events: none;
        }
        .panel-kicker {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 8px 14px;
            border-radius: 999px;
            color: #dff6ff;
            background: rgba(255,255,255,0.08);
            border: 1px solid rgba(255,255,255,0.10);
            font-size: 12px;
            font-weight: 800;
            margin-bottom: 14px;
        }
        .aj-card-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 14px;
            margin-top: 16px;
        }
        .aj-card {
            display: block;
            padding: 18px;
            border-radius: 22px;
            text-decoration: none;
            background: linear-gradient(180deg, rgba(255,255,255,0.05), rgba(255,255,255,0.025));
            border: 1px solid rgba(255,255,255,0.08);
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.05);
            transition: transform 180ms ease, border-color 180ms ease, box-shadow 180ms ease;
        }
        .aj-card:hover {
            transform: translateY(-4px);
            border-color: rgba(103,217,255,0.34);
            box-shadow: 0 16px 30px rgba(0,0,0,0.18);
        }
        .aj-card-tag {
            color: #8ddfff;
            font-size: 12px;
            font-weight: 800;
            margin-bottom: 10px;
        }
        .aj-card-title {
            color: white;
            font-size: 20px;
            line-height: 1.7;
            font-weight: 800;
            margin-bottom: 12px;
        }
        .aj-card-meta {
            color: #9db2c7;
            font-size: 13px;
            font-weight: 700;
        }
        .spotlight-stack {
            display: grid;
            gap: 18px;
        }
        .local-pulse {
            display: grid;
            gap: 12px;
            margin-top: 14px;
        }
        .pulse-item {
            padding: 14px 16px;
            border-radius: 18px;
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(255,255,255,0.06);
        }
        .pulse-label {
            color: #8ddfff;
            font-size: 12px;
            font-weight: 800;
            margin-bottom: 6px;
        }
        .pulse-title {
            color: white;
            font-size: 17px;
            font-weight: 800;
            line-height: 1.7;
        }
        .schedule-table {
            display: grid;
            gap: 12px;
            margin-top: 12px;
        }
        .schedule-row {
            display: grid;
            grid-template-columns: 72px 1fr auto;
            gap: 12px;
            align-items: center;
            padding: 14px 16px;
            border-radius: 18px;
            background: rgba(255,255,255,0.04);
            border: 1px solid rgba(255,255,255,0.06);
        }
        .schedule-clock {
            color: #f8c15c;
            font-size: 22px;
            font-weight: 900;
        }
        .schedule-name {
            color: white;
            font-size: 17px;
            font-weight: 800;
        }
        .schedule-state {
            color: #9edfff;
            font-size: 13px;
            font-weight: 700;
        }
        .ticker-wrap {
            margin-bottom: 18px;
            padding: 12px 18px;
            border-radius: 22px;
            border: 1px solid rgba(255,255,255,0.08);
            background: #05070b;
            box-shadow: 0 18px 50px rgba(0,0,0,0.28);
            overflow: hidden;
        }
        .ticker-inner {
            display: flex;
            align-items: center;
            gap: 16px;
            overflow: hidden;
        }
        .ticker-label {
            flex: 0 0 auto;
            padding: 8px 14px;
            border-radius: 999px;
            background: linear-gradient(135deg, #991b1b, #7f1d1d);
            color: white;
            font-size: 14px;
            font-weight: 900;
            letter-spacing: 0.2px;
            box-shadow: 0 10px 24px rgba(185,28,28,0.22);
        }
        .ticker-source {
            flex: 0 0 auto;
            padding: 7px 12px;
            border-radius: 999px;
            background: rgba(185,28,28,0.08);
            border: 1px solid rgba(185,28,28,0.12);
            color: #fca5a5;
            font-size: 14px;
            font-weight: 800;
            white-space: nowrap;
        }
        .ticker-track {
            position: relative;
            flex: 1 1 auto;
            overflow: hidden;
            white-space: nowrap;
        }
        .ticker-items {
            display: inline-flex;
            align-items: center;
            white-space: nowrap;
            color: #fecaca;
            font-size: 21px;
            font-weight: 900;
            line-height: 1.7;
            letter-spacing: 0.2px;
            text-shadow: 0 0 14px rgba(239,68,68,0.18);
            width: max-content;
            min-width: 100%;
            gap: 0;
            animation: tickerMove 28s linear infinite;
            will-change: transform;
            font-family: 'Cairo', sans-serif;
        }
        .ticker-items.static {
            animation: none;
            min-width: auto;
        }
        .ticker-link {
            color: #f87171 !important;
            text-decoration: none;
            font-weight: 900;
        }
        .ticker-link:visited {
            color: #f87171 !important;
        }
        .ticker-link:hover {
            color: #ffffff !important;
        }
        .ticker-link.static {
            cursor: default;
            color: #f87171 !important;
        }
        .ticker-sep {
            color: #dc2626;
            padding: 0 22px;
            flex: 0 0 auto;
            font-size: 20px;
            font-weight: 900;
        }
        @keyframes tickerMove {
            0% { transform: translateX(0); }
            100% { transform: translateX(50%); }
        }
        @media (max-width: 980px) {
            .hero { min-height: 560px; }
            .hero-content {
                left: 16px;
                right: 16px;
                bottom: 16px;
                margin: 0;
                padding: 24px;
            }
            .hero h1 { font-size: 46px; }
            .hero p { font-size: 18px; }
            .premium-shell { grid-template-columns: 1fr; }
            .aj-card-grid { grid-template-columns: 1fr; }
            .schedule-row { grid-template-columns: 64px 1fr; }
            .schedule-state { grid-column: 1 / -1; }
            .brand-logo-shell {
                width: 66px;
                height: 66px;
            }
            .brand-logo {
                width: 50px;
                height: 50px;
            }
            .intro-logo-shell {
                width: 146px;
                height: 146px;
            }
            .intro-logo {
                width: 100px;
                height: 100px;
            }
            .intro-video-wrap {
                height: 180px;
            }
            .intro-title { font-size: 40px; }
            .intro-text { font-size: 17px; }
            .topbar { flex-direction: column; align-items: flex-start; }
            .nav { justify-content: flex-start; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def get_published_news() -> list[dict]:
    return [item for item in st.session_state.news_items if not item["archived"]]


def get_archived_news() -> list[dict]:
    return [item for item in st.session_state.news_items if item["archived"]]


def can_manage_news() -> bool:
    return st.session_state.authenticated and st.session_state.role in {"editor", "admin"}


def is_admin() -> bool:
    return st.session_state.authenticated and st.session_state.role == "admin"


def get_priority_badge_class(value: str) -> str:
    normalized = value.strip()
    if normalized in {"عاجل", "LIVE"}:
        return "news-priority urgent"
    return "news-priority neutral"


def normalize_news_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def validate_news_input(title: str, summary: str, news_id: int | None = None) -> list[str]:
    normalized_title = normalize_news_text(title)
    normalized_summary = normalize_news_text(summary)
    errors: list[str] = []

    if not normalized_title:
        errors.append("أدخلي عنوان الخبر.")
    elif len(normalized_title) < 8:
        errors.append("عنوان الخبر قصير جدًا. اجعليه أوضح وأكثر دقة.")
    elif len(normalized_title) > 140:
        errors.append("عنوان الخبر طويل جدًا. اختصريه إلى 140 حرفًا أو أقل.")

    if not normalized_summary:
        errors.append("أدخلي ملخص الخبر.")
    elif len(normalized_summary) < 25:
        errors.append("ملخص الخبر قصير جدًا. أضيفي تفاصيل أوضح قبل النشر.")
    elif len(normalized_summary) > 600:
        errors.append("ملخص الخبر طويل جدًا. اختصريه إلى 600 حرف أو أقل.")

    duplicate_title = next(
        (
            item for item in st.session_state.news_items
            if normalize_news_text(item["title"]).casefold() == normalized_title.casefold()
            and item["id"] != news_id
        ),
        None,
    )
    if duplicate_title:
        errors.append("يوجد خبر آخر بنفس العنوان تقريبًا. عدّلي العنوان لتجنب التكرار.")

    return errors


def compute_metrics(news_items: list[dict]) -> list[tuple[str, str, str]]:
    urgent_count = sum(1 for item in news_items if item["priority"] == "عاجل")
    exclusive_count = sum(1 for item in news_items if item["priority"] == "حصري")
    category_count = len({item["category"] for item in news_items})
    total = len(news_items)
    return [
        ("الأخبار المنشورة", str(total), "+08%"),
        ("العاجل الآن", str(urgent_count), "+03"),
        ("الأقسام النشطة", str(category_count), "+01"),
        ("المحتوى الحصري", str(exclusive_count), "+02"),
    ]


def get_sections(news_items: list[dict]) -> list[dict]:
    counts: dict[str, int] = {}
    for item in news_items:
        counts[item["category"]] = counts.get(item["category"], 0) + 1
    return [{"name": name, "count": f"{count} مادة", "color": SECTION_COLORS.get(name, "#38bdf8")} for name, count in counts.items()]


def handle_login(username: str, password: str) -> None:
    user = USERS.get(username)
    if user and user["password"] == password:
        st.session_state.authenticated = True
        st.session_state.username = username
        st.session_state.role = user["role"]
        st.rerun()
        return
    st.error("اسم المستخدم أو كلمة المرور غير صحيحة.")


def logout() -> None:
    st.session_state.authenticated = False
    st.session_state.username = ""
    st.session_state.role = "viewer"
    st.session_state.active_page = "الرئيسية"
    st.rerun()


def add_news(title: str, category: str, priority: str, summary: str) -> None:
    clean_title = normalize_news_text(title)
    clean_summary = normalize_news_text(summary)
    st.session_state.news_items.insert(
        0,
        {
            "id": st.session_state.next_news_id,
            "title": clean_title,
            "category": category,
            "priority": priority,
            "summary": clean_summary,
            "time": f"الآن • {datetime.now().strftime('%H:%M')}",
            "author": st.session_state.username,
            "status": "منشور",
            "archived": False,
        },
    )
    st.session_state.next_news_id += 1


def get_news_by_id(news_id: int) -> dict | None:
    for item in st.session_state.news_items:
        if item["id"] == news_id:
            return item
    return None


def set_editing_news(news_id: int) -> None:
    st.session_state.editing_news_id = news_id


def clear_editing_news() -> None:
    st.session_state.editing_news_id = None


def update_news(news_id: int, title: str, category: str, priority: str, summary: str) -> None:
    item = get_news_by_id(news_id)
    if not item:
        return
    item["title"] = normalize_news_text(title)
    item["category"] = category
    item["priority"] = priority
    item["summary"] = normalize_news_text(summary)
    item["time"] = f"تم التعديل • {datetime.now().strftime('%H:%M')}"


def archive_news(news_id: int) -> None:
    for item in st.session_state.news_items:
        if item["id"] == news_id:
            item["archived"] = True
            item["status"] = "أرشيف"
            break


def restore_news(news_id: int) -> None:
    for item in st.session_state.news_items:
        if item["id"] == news_id:
            item["archived"] = False
            item["status"] = "منشور"
            break


def delete_news(news_id: int) -> None:
    st.session_state.news_items = [item for item in st.session_state.news_items if item["id"] != news_id]
    if st.session_state.editing_news_id == news_id:
        clear_editing_news()


def get_intro_video_path() -> Path | None:
    for path in VIDEO_PATHS:
        if path.exists():
            return path
    return None


def get_logo_path() -> Path | None:
    for path in LOGO_PATHS:
        if path.exists():
            return path
    return None


def get_director_photo_path() -> Path | None:
    for path in DIRECTOR_PHOTO_PATHS:
        if path.exists():
            return path
    return None


def build_logo_data_uri() -> str:
    logo_path = get_logo_path()
    if not logo_path:
        return ""
    return build_data_uri(logo_path)


def build_data_uri(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".svg":
        mime = "image/svg+xml"
    elif ext in {".jpg", ".jpeg"}:
        mime = "image/jpeg"
    elif ext == ".mp4":
        mime = "video/mp4"
    elif ext == ".webm":
        mime = "video/webm"
    elif ext == ".mp3":
        mime = "audio/mpeg"
    else:
        mime = f"image/{ext.lstrip('.')}"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def get_intro_audio_path() -> Path | None:
    for path in AUDIO_PATHS:
        if path.exists():
            return path
    return None


def build_live_stream_embed(frame_class: str, title: str) -> str:
    return f"""
    <iframe
        class="{frame_class}"
        src="{AL_JAZEERA_LIVE_EMBED_URL}"
        title="{title}"
        loading="lazy"
        referrerpolicy="strict-origin-when-cross-origin"
        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
        allowfullscreen
    ></iframe>
    """


def get_unmuted_live_embed_url() -> str:
    return AL_JAZEERA_LIVE_EMBED_URL.replace("&mute=1", "&mute=0")


@st.cache_data(ttl=60, show_spinner=False)
def fetch_aljazeera_breaking_items() -> list[dict[str, str]]:
    try:
        request = Request(
            AL_JAZEERA_HOME_URL,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0 Safari/537.36"
                )
            },
        )
        with urlopen(request, timeout=8) as response:
            html = response.read().decode("utf-8", errors="ignore")
    except (URLError, TimeoutError, OSError):
        return []

    cleaned = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    cleaned = re.sub(r"<style.*?</style>", " ", cleaned, flags=re.S | re.I)
    cleaned = re.sub(r"<[^>]+>", "\n", cleaned)
    lines = [unescape(re.sub(r"\s+", " ", line)).strip() for line in cleaned.splitlines()]
    lines = [line for line in lines if line]

    start_index = next((index for index, line in enumerate(lines) if line.startswith("عاجل")), -1)
    if start_index == -1:
        return []

    ignored_patterns = (
        "عاجل",
        "تغطية مباشرة",
        "play",
        "live-blue",
        "list ",
        "caret-",
        "نشر منذ",
        "منذ ",
        "##",
        "Image:",
    )

    items: list[dict[str, str]] = []
    seen_titles: set[str] = set()
    for line in lines[start_index + 1 : start_index + 40]:
        normalized = line.strip("•،, ")
        if (
            not normalized
            or len(normalized) < 16
            or any(normalized.startswith(pattern) for pattern in ignored_patterns)
            or re.fullmatch(r"منذ \d+\S*", normalized)
        ):
            continue
        if normalized in seen_titles:
            continue
        seen_titles.add(normalized)
        items.append({"title": normalized, "url": AL_JAZEERA_HOME_URL})
        if len(items) >= 6:
            break
    return items


class AlJazeeraLinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[dict[str, str]] = []
        self.current_href: str | None = None
        self.current_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "a":
            return
        attrs_dict = dict(attrs)
        href = attrs_dict.get("href")
        if href:
            self.current_href = href
            self.current_text = []

    def handle_data(self, data: str) -> None:
        if self.current_href is not None:
            self.current_text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() != "a" or self.current_href is None:
            return
        text = unescape(re.sub(r"\s+", " ", "".join(self.current_text))).strip(" •،,\n\t")
        if text:
            self.links.append({"href": self.current_href, "text": text})
        self.current_href = None
        self.current_text = []


def sanitize_aljazeera_title(text: str) -> str:
    cleaned = unescape(re.sub(r"\s+", " ", text)).strip(" •،,\n\t")
    cleaned = re.sub(r"https?://\S+", "", cleaned)
    cleaned = re.sub(r"www\.\S+", "", cleaned)
    cleaned = re.sub(r"<[^>]*>", "", cleaned)
    cleaned = re.sub(r"(class=|href=|div|span|a/?>|/div|/a)", "", cleaned, flags=re.I)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" •،,\n\t")
    return cleaned


@st.cache_data(ttl=120, show_spinner=False)
def fetch_aljazeera_latest_items() -> list[dict[str, str]]:
    try:
        request = Request(
            AL_JAZEERA_HOME_URL,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0 Safari/537.36"
                )
            },
        )
        with urlopen(request, timeout=8) as response:
            html = response.read().decode("utf-8", errors="ignore")
    except (URLError, TimeoutError, OSError):
        return []

    parser = AlJazeeraLinkParser()
    parser.feed(html)
    items: list[dict[str, str]] = []
    seen_titles: set[str] = set()
    for link in parser.links:
        href = link["href"]
        title = sanitize_aljazeera_title(link["text"])
        if (
            not title
            or len(title) < 20
            or len(title) > 160
            or title in seen_titles
            or href.startswith("#")
            or "video/live" in href
            or href.startswith("javascript:")
            or any(token in title.lower() for token in ("class=", "href=", "<div", "</a", "www."))
        ):
            continue
        if not any(token in href for token in ("/news/", "/politics/", "/economy/", "/culture/", "/sport/", "/program/")):
            continue
        seen_titles.add(title)
        items.append(
            {
                "title": title,
                "url": urljoin(AL_JAZEERA_HOME_URL, href),
                "tag": "آخر أخبار الجزيرة",
            }
        )
        if len(items) >= 6:
            break
    return items


def build_breaking_items() -> list[dict[str, str]]:
    external_items = fetch_aljazeera_breaking_items()
    if external_items:
        return external_items

    published = get_published_news()
    if not published:
        return [{"title": "لا توجد أخبار منشورة حاليًا داخل المنصة.", "url": "#"}]
    urgent_first = sorted(
        published,
        key=lambda item: (item.get("priority") != "عاجل", -item.get("id", 0)),
    )
    return [{"title": item["title"], "url": "#"} for item in urgent_first[:6]]


def render_breaking_ticker() -> None:
    external_items = fetch_aljazeera_breaking_items()
    items = external_items if external_items else build_breaking_items()
    source_label = "المصدر: الجزيرة نت" if external_items else "المصدر: المنصة"
    ticker_links = [
        f"<a class='ticker-link' href='{item['url']}' target='_blank' rel='noopener noreferrer'>{item['title']}</a>"
        if item["url"] != "#"
        else f"<span class='ticker-link static'>{item['title']}</span>"
        for item in items
    ]
    duplicated_links = ticker_links + ticker_links if len(ticker_links) > 1 else ticker_links
    ticker_html = "<span class='ticker-sep'>•</span>".join(duplicated_links)
    st.markdown(
        f"""
        <div class="ticker-wrap" dir="rtl">
            <div class="ticker-inner">
                <div class="ticker-label">عاجل</div>
                <div class="ticker-source">{source_label}</div>
                <div class="ticker-track">
                    <div class="ticker-items{' static' if len(ticker_links) <= 1 else ''}">{ticker_html}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_live_datetime_bar() -> None:
    components.html(
        """
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&display=swap" rel="stylesheet">
        <div id="bedia-live-bar" style="
            display:flex;
            justify-content:space-between;
            align-items:center;
            gap:14px;
            padding:12px 18px;
            margin-bottom:18px;
            border-radius:22px;
            border:1px solid rgba(255,255,255,0.08);
            background:#05070b;
            color:#eef6ff;
            font-family:'Space Grotesk', sans-serif;
            box-shadow:0 18px 50px rgba(0,0,0,0.28);
            direction:ltr;
        ">
            <div style="font-size:13px;color:#9edfff;font-weight:700;letter-spacing:0.12em;text-transform:uppercase;">Live Time</div>
            <div id="bedia-live-datetime" style="font-size:15px;font-weight:800;color:white;letter-spacing:0.04em;"></div>
        </div>
        <script>
        const target = document.getElementById("bedia-live-datetime");
        function updateClock() {
            const now = new Date();
            const date = now.toLocaleDateString("en-US", { weekday: "long", year: "numeric", month: "long", day: "numeric" });
            const time = now.toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit", second: "2-digit" });
            target.textContent = `${date} • ${time}`;
        }
        updateClock();
        setInterval(updateClock, 1000);
        </script>
        """,
        height=64,
    )


def render_intro_screen() -> None:
    if not st.session_state.show_intro:
        return

    logo_data_uri = build_logo_data_uri()
    logo_html = f"<div class='intro-logo-shell'><img class='intro-logo' src='{logo_data_uri}' /></div>" if logo_data_uri else ""
    video_html = f"""
        <div class="intro-video-wrap">
            {build_live_stream_embed("intro-video", "البث المباشر لقناة الجزيرة")}
        </div>
    """
    components.html(
        f"""
        <html dir="rtl">
        <head>
        <style>
        body {{
            margin: 0;
            background: transparent;
            font-family: Cairo, sans-serif;
        }}
        .intro-overlay {{
            min-height: 720px;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 0;
            background:
                radial-gradient(circle at 20% 18%, rgba(239,68,68,0.26), transparent 22%),
                radial-gradient(circle at 80% 82%, rgba(220,38,38,0.24), transparent 24%),
                radial-gradient(circle at center, rgba(127,29,29,0.22), transparent 34%),
                linear-gradient(135deg, #2b060c 0%, #5a0b16 48%, #7f1d1d 100%);
            animation: introBackdropPulse 6.5s ease-in-out infinite;
        }}
        .intro-card {{
            width: min(920px, 100%);
            padding: 34px;
            border-radius: 34px;
            background: linear-gradient(180deg, rgba(92,18,28,0.88), rgba(49,8,15,0.94));
            border: 1px solid rgba(248,113,113,0.24);
            box-shadow: 0 28px 90px rgba(35,7,12,0.42), 0 0 40px rgba(185,28,28,0.18);
            text-align: center;
            backdrop-filter: blur(18px);
            position: relative;
            overflow: hidden;
            color: white;
            animation: introCardFloat 5.2s ease-in-out infinite;
        }}
        .intro-kicker {{
            display: inline-flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 18px;
            padding: 10px 16px;
            border-radius: 999px;
            background: rgba(127,29,29,0.52);
            border: 1px solid rgba(248,113,113,0.26);
            color: #fee2e2;
            font-size: 13px;
            font-weight: 700;
            animation: haloPulse 4.2s ease-in-out infinite;
        }}
        .intro-video-wrap {{
            position: relative;
            width: 100%;
            height: 240px;
            margin-bottom: 22px;
            border-radius: 28px;
            overflow: hidden;
            border: 1px solid rgba(255,255,255,0.10);
            background: linear-gradient(180deg, rgba(255,255,255,0.04), rgba(255,255,255,0.02));
        }}
        .intro-video-wrap::before {{
            content: "";
            position: absolute;
            inset: 0;
            background:
                linear-gradient(180deg, rgba(4,10,20,0.22), rgba(4,10,20,0.55)),
                radial-gradient(circle at 18% 20%, rgba(31,195,255,0.16), transparent 24%);
            z-index: 1;
            pointer-events: none;
        }}
        .intro-video {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: center 85%;
            display: block;
            filter: brightness(0.62) saturate(1.06) contrast(1.03);
            transform: scale(1.05);
            background: #0a1018;
        }}
        .intro-logo-shell {{
            position: relative;
            width: 180px;
            height: 180px;
            margin: 0 auto 22px auto;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 40px;
            background: linear-gradient(180deg, rgba(255,255,255,0.10), rgba(255,255,255,0.04));
            border: 1px solid rgba(255,255,255,0.12);
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.12), 0 24px 50px rgba(0,0,0,0.22);
        }}
        .intro-logo-shell::before {{
            content: "";
            position: absolute;
            inset: -18px;
            border-radius: 52px;
            background: radial-gradient(circle, rgba(248,113,113,0.32) 0%, rgba(220,38,38,0.16) 42%, transparent 74%);
            filter: blur(16px);
            z-index: 0;
        }}
        .intro-logo {{
            position: relative;
            z-index: 1;
            width: 126px;
            height: 126px;
            object-fit: contain;
        }}
        .intro-divider {{
            width: 120px;
            height: 3px;
            margin: 0 auto 22px auto;
            border-radius: 999px;
            background: linear-gradient(90deg, transparent, rgba(248,113,113,0.95), transparent);
            box-shadow: 0 0 24px rgba(248,113,113,0.34);
        }}
        .intro-title {{
            font-size: 56px;
            font-weight: 900;
            color: white;
            margin-bottom: 14px;
            line-height: 1.1;
        }}
        .intro-title span {{ color: #fca5a5; }}
        .intro-text {{
            max-width: 650px;
            margin: 0 auto 22px auto;
            color: #fee2e2;
            line-height: 1.9;
            font-size: 20px;
        }}
        .intro-progress {{
            width: min(320px, 100%);
            height: 6px;
            margin: 20px auto 0 auto;
            border-radius: 999px;
            background: rgba(255,255,255,0.08);
            overflow: hidden;
            border: 1px solid rgba(255,255,255,0.06);
        }}
        .intro-progress-bar {{
            width: 100%;
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, #b91c1c, #ef4444, #b91c1c);
            box-shadow: 0 0 22px rgba(239,68,68,0.28);
            transform-origin: right center;
            animation: introProgress 3.8s linear forwards;
        }}
        @keyframes haloPulse {{
            0% {{ opacity: 0.72; transform: scale(0.97); }}
            50% {{ opacity: 1; transform: scale(1.03); }}
            100% {{ opacity: 0.72; transform: scale(0.97); }}
        }}
        @keyframes introBackdropPulse {{
            0% {{ filter: saturate(1) brightness(1); }}
            50% {{ filter: saturate(1.08) brightness(1.05); }}
            100% {{ filter: saturate(1) brightness(1); }}
        }}
        @keyframes introCardFloat {{
            0% {{ transform: translateY(0px) scale(1); }}
            50% {{ transform: translateY(-8px) scale(1.01); }}
            100% {{ transform: translateY(0px) scale(1); }}
        }}
        @keyframes introProgress {{
            0% {{ transform: scaleX(0); }}
            100% {{ transform: scaleX(1); }}
        }}
        </style>
        </head>
        <body>
            <div class="intro-overlay">
                <div class="intro-card">
                    <div class="intro-kicker">بث افتتاحي • هوية بصرية إخبارية • دخول فاخر</div>
                    {video_html}
                    {logo_html}
                    <div class="intro-divider"></div>
                    <div class="intro-title">{st.session_state.channel_name} <span>الإعلامية</span></div>
                    <div class="intro-text">
                        منصة أخبار رقمية بحضور بصري فاخر، شاشة افتتاحية أنيقة، وتجربة دخول حديثة
                        تمهّد للمحتوى قبل الانتقال إلى الواجهة الرئيسية.
                    </div>
                    <div class="intro-progress"><div class="intro-progress-bar"></div></div>
                </div>
            </div>
        </body>
        </html>
        """,
        height=760,
        scrolling=False,
    )
    time.sleep(3.8)
    st.session_state.show_intro = False
    st.rerun()


def render_sidebar() -> None:
    with st.sidebar:
        logo_path = get_logo_path()
        if logo_path:
            st.image(str(logo_path), width=96)
        st.markdown(f"## {st.session_state.channel_name}")
        st.caption("لوحة إدارة الأخبار والمحتوى")

        st.markdown("### دخول المستخدمين")
        if st.session_state.authenticated:
            user_info = USERS[st.session_state.username]
            st.success(f"{st.session_state.username} • {user_info['label']}")
            if st.button("تسجيل الخروج", use_container_width=True):
                logout()
        else:
            with st.form("login_form"):
                username = st.text_input("اسم المستخدم")
                password = st.text_input("كلمة المرور", type="password")
                login_submitted = st.form_submit_button("دخول", use_container_width=True)
            if login_submitted:
                handle_login(username, password)

        available_pages = ROLE_PAGES[st.session_state.role] if st.session_state.authenticated else ROLE_PAGES["viewer"]
        st.markdown("---")
        st.markdown("### الصفحات")
        st.session_state.active_page = st.radio(
            "التنقل",
            available_pages,
            index=available_pages.index(st.session_state.active_page) if st.session_state.active_page in available_pages else 0,
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.markdown("### إعدادات الهوية")
        st.session_state.channel_name = st.text_input("اسم المنصة", value=st.session_state.channel_name, disabled=not is_admin())
        st.session_state.hero_note = st.text_input("سطر الوصف العلوي", value=st.session_state.hero_note, disabled=not is_admin())

        st.markdown("---")
        st.markdown("### إضافة خبر جديد")
        if not can_manage_news():
            st.info("النشر متاح فقط للمحرر أو مدير غرفة الأخبار.")
        with st.form("news_form", clear_on_submit=True):
            title = st.text_input("عنوان الخبر", disabled=not can_manage_news())
            category = st.selectbox("القسم", ["رئيسي", "تحليلات", "تغطيات", "وسائط", "اقتصاد", "رياضة"], disabled=not can_manage_news())
            priority = st.selectbox("الأولوية", ["عاجل", "مهم", "حصري", "جديد"], disabled=not can_manage_news())
            summary = st.text_area("ملخص الخبر", height=110, disabled=not can_manage_news())
            submit_news = st.form_submit_button("نشر الخبر", use_container_width=True, disabled=not can_manage_news())
        if submit_news:
            if not can_manage_news():
                st.warning("هذه الصلاحية متاحة للمحررين والمدير فقط.")
            else:
                errors = validate_news_input(title, summary)
                if errors:
                    for error in errors:
                        st.warning(error)
                    return
                add_news(title, category, priority, summary)
                st.success("تمت إضافة الخبر إلى لوحة الأخبار.")
                st.rerun()

        if is_admin():
            st.markdown("---")
            editing_item = get_news_by_id(st.session_state.editing_news_id) if st.session_state.editing_news_id else None
            st.markdown("### لوحة تعديل الأدمن")
            if editing_item:
                with st.form("edit_news_form"):
                    edit_title = st.text_input("تعديل العنوان", value=editing_item["title"])
                    edit_category = st.selectbox(
                        "تعديل القسم",
                        ["رئيسي", "تحليلات", "تغطيات", "وسائط", "اقتصاد", "رياضة"],
                        index=["رئيسي", "تحليلات", "تغطيات", "وسائط", "اقتصاد", "رياضة"].index(editing_item["category"]),
                    )
                    edit_priority = st.selectbox(
                        "تعديل الأولوية",
                        ["عاجل", "مهم", "حصري", "جديد"],
                        index=["عاجل", "مهم", "حصري", "جديد"].index(editing_item["priority"]),
                    )
                    edit_summary = st.text_area("تعديل الملخص", value=editing_item["summary"], height=110)
                    save_edit = st.form_submit_button("حفظ التعديلات", use_container_width=True)
                if save_edit:
                    errors = validate_news_input(edit_title, edit_summary, news_id=editing_item["id"])
                    if errors:
                        for error in errors:
                            st.warning(error)
                    else:
                        update_news(editing_item["id"], edit_title, edit_category, edit_priority, edit_summary)
                        clear_editing_news()
                        st.success("تم حفظ التعديلات.")
                        st.rerun()
                if st.button("إلغاء التعديل", use_container_width=True):
                    clear_editing_news()
                    st.rerun()
            else:
                st.caption("اضغط زر `تعديل` من أي خانة خبر لفتحها هنا.")
            if st.button("إعادة البيانات الافتراضية", use_container_width=True):
                st.session_state.news_items = [item.copy() for item in DEFAULT_NEWS]
                st.session_state.next_news_id = len(DEFAULT_NEWS) + 1
                clear_editing_news()
                st.rerun()


def render_topbar() -> None:
    pages = ROLE_PAGES[st.session_state.role] if st.session_state.authenticated else ROLE_PAGES["viewer"]
    pills = "".join(f"<div class='nav-pill'>{escape(page)}</div>" for page in pages)
    logo_html = ""
    logo_data_uri = build_logo_data_uri()
    if logo_data_uri:
        logo_html = f"<div class='brand-logo-shell'><img class='brand-logo' src='{logo_data_uri}' /></div>"
    st.markdown(
        f"""
        <div class="topbar" dir="rtl">
            <div class="nav">{pills}</div>
            <div class="brand-wrap">
                <div>
                    <p class="brand-title">{escape(st.session_state.channel_name)}</p>
                    <p class="brand-sub">منصة أخبار محلية عن مدينة بديا ومحافظات الوطن</p>
                </div>
                {logo_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero(news_items: list[dict]) -> None:
    lead_story = news_items[0] if news_items else {"title": "لا توجد أخبار منشورة بعد", "priority": "جديد", "category": "رئيسي"}
    biddya_description = (
        "بديا مدينة فلسطينية عريقة في محافظة سلفيت، تتميز بتاريخها الممتد وطبيعتها "
        "الجميلة ومكانتها الاجتماعية والوطنية، وتُعرف بأهلها الكرام وحضورها الثقافي "
        "والزراعي الذي يمنحها طابعًا خاصًا بين مدن وبلدات المنطقة."
    )
    video_html = f"""
        <div class="video-shell">
            <div class="video-frame">
                <div class="sound-hint">إذا لم يعمل الصوت تلقائيًا، اضغط على البث لتفعيله</div>
                <button class="sound-boost-btn" type="button" onclick="enableLiveSound()">تعليّة صوت البث</button>
                {build_live_stream_embed("intro-video", "البث المباشر لقناة الجزيرة")}
            </div>
        </div>
    """
    components.html(
        f"""
        <html dir="rtl">
        <head>
        <style>
        body {{
            margin: 0;
            background: transparent;
            font-family: Cairo, sans-serif;
        }}
        .hero {{
            position: relative;
            overflow: hidden;
            border-radius: 34px;
            background:
                radial-gradient(circle at top left, rgba(239,68,68,0.08), transparent 26%),
                linear-gradient(135deg, rgba(0,0,0,0.98), rgba(10,10,10,0.96));
            border: 1px solid rgba(255,255,255,0.07);
            box-shadow: 0 24px 80px rgba(0,0,0,0.28);
            padding: 14px;
        }}
        .hero-layout {{
            display: grid;
            gap: 22px;
        }}
        .video-shell {{
            min-height: 610px;
            border-radius: 28px;
            overflow: hidden;
            position: relative;
            background: linear-gradient(180deg, rgba(8,14,24,0.92), rgba(6,10,18,0.92));
            padding: 12px;
        }}
        .video-shell::before {{
            content: "";
            position: absolute;
            inset: 0;
            background:
                linear-gradient(180deg, rgba(4,10,20,0.08) 0%, rgba(4,10,20,0.08) 25%, rgba(4,10,20,0.28) 100%),
                linear-gradient(90deg, rgba(4,10,20,0.18) 0%, rgba(4,10,20,0.06) 48%, rgba(4,10,20,0.16) 100%);
            pointer-events: none;
            z-index: 2;
        }}
        .video-shell::after {{
            content: "";
            position: absolute;
            inset: 10px;
            border-radius: 28px;
            border: 1px solid rgba(255,255,255,0.06);
            background: linear-gradient(180deg, rgba(255,255,255,0.015), rgba(255,255,255,0.005));
            pointer-events: none;
            z-index: 3;
        }}
        .video-frame {{
            position: relative;
            width: 100%;
            min-height: 580px;
            border-radius: 28px;
            overflow: hidden;
            background: linear-gradient(180deg, rgba(2,6,12,0.88), rgba(8,14,24,0.88));
            border: 1px solid rgba(255,255,255,0.08);
            display: flex;
            align-items: flex-end;
            justify-content: center;
            box-shadow:
                inset 0 1px 0 rgba(255,255,255,0.08),
                inset 0 0 0 1px rgba(255,255,255,0.03),
                0 16px 40px rgba(0,0,0,0.22),
                0 0 0 1px rgba(103,232,249,0.06),
                0 0 24px rgba(103,232,249,0.08);
            z-index: 1;
        }}
        .video-frame::before {{
            content: "";
            position: absolute;
            inset: 0;
            background:
                linear-gradient(180deg, rgba(255,255,255,0.025), transparent 10%),
                radial-gradient(circle at top center, rgba(103,232,249,0.04), transparent 22%),
                linear-gradient(115deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0.02) 18%, transparent 32%);
            pointer-events: none;
            z-index: 1;
        }}
        .video-frame::after {{
            content: "";
            position: absolute;
            inset: 10px;
            border-radius: 26px;
            border: 1px solid rgba(255,255,255,0.07);
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.05);
            pointer-events: none;
            z-index: 2;
        }}
        .sound-hint {{
            position: absolute;
            left: 18px;
            bottom: 18px;
            z-index: 4;
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 12px 16px;
            border-radius: 18px;
            background: rgba(7, 15, 28, 0.74);
            border: 1px solid rgba(255,255,255,0.12);
            color: #f3f8ff;
            font-size: 14px;
            font-weight: 700;
            backdrop-filter: blur(10px);
            box-shadow: 0 14px 30px rgba(0,0,0,0.20);
        }}
        .sound-hint::before {{
            content: "🔊";
            font-size: 16px;
            line-height: 1;
        }}
        .sound-boost-btn {{
            position: absolute;
            right: 18px;
            bottom: 18px;
            z-index: 4;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            padding: 12px 18px;
            border-radius: 18px;
            background: linear-gradient(135deg, #b91c1c, #7f1d1d);
            border: 1px solid rgba(255,255,255,0.14);
            color: #ffffff;
            text-decoration: none;
            font-size: 14px;
            font-weight: 900;
            box-shadow: 0 14px 30px rgba(127,29,29,0.28);
            backdrop-filter: blur(10px);
            cursor: pointer;
        }}
        .sound-boost-btn:hover {{
            filter: brightness(1.08);
        }}
        .intro-video {{
            width: 100%;
            height: 580px;
            display: block;
            background: #050b14;
            border: 0;
            border-radius: 26px;
        }}
        .video-badge {{
            display: inline-flex;
            align-items: center;
            position: relative;
            z-index: 1;
            padding: 10px 14px;
            border-radius: 999px;
            background: rgba(4,10,20,0.34);
            border: 1px solid rgba(255,255,255,0.10);
            color: #f2f8ff;
            backdrop-filter: blur(10px);
            font-size: 13px;
            font-weight: 700;
        }}
        .hero-content {{
            padding: 36px 38px;
            border-radius: 30px;
            background: linear-gradient(180deg, rgba(8,8,8,0.78), rgba(18,18,18,0.92));
            border: 1px solid rgba(255,255,255,0.10);
            backdrop-filter: blur(14px);
            box-shadow: 0 24px 50px rgba(0,0,0,0.24);
            color: white;
        }}
        .eyebrow {{
            display: inline-block;
            padding: 10px 16px;
            border-radius: 999px;
            background: rgba(255,255,255,0.10);
            color: #dff8ff;
            margin-bottom: 18px;
            font-size: 14px;
        }}
        h1 {{
            margin: 0 0 14px 0;
            font-size: 74px;
            line-height: 1.08;
            font-weight: 900;
            color: white;
        }}
        h1 span {{ color: #ef4444; }}
        p {{
            font-size: 22px;
            line-height: 1.85;
            color: #d3e5f6;
            max-width: 980px;
            margin-bottom: 16px;
        }}
        .hero-credit {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 24px;
            color: #ff4d5f;
            font-size: 24px;
            font-weight: 900;
            text-shadow: 0 0 18px rgba(255, 77, 95, 0.28);
            animation: creditPulse 1.5s ease-in-out infinite;
        }}
        .hero-credit::before {{
            content: "!";
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 28px;
            height: 28px;
            border-radius: 999px;
            background: rgba(255, 77, 95, 0.16);
            border: 1px solid rgba(255, 77, 95, 0.38);
            color: #ff7a86;
        }}
        .hero-actions {{
            display: flex;
            gap: 14px;
            flex-wrap: wrap;
        }}
        .hero-meta {{
            display: flex;
            gap: 12px;
            flex-wrap: wrap;
            margin-bottom: 18px;
        }}
        .hero-btn {{
            display: inline-block;
            position: relative;
            overflow: hidden;
            padding: 14px 22px;
            font-weight: 800;
            border-radius: 999px;
            box-shadow: 0 14px 35px rgba(0,0,0,0.18);
        }}
        .hero-btn.primary {{
            background: linear-gradient(135deg, #2cc8ff, #0b7dff 55%, #0764e8 100%);
            color: white;
            border: 1px solid rgba(255,255,255,0.12);
        }}
        .hero-btn.secondary {{
            background: rgba(255,255,255,0.10);
            color: white;
            border: 1px solid rgba(255,255,255,0.14);
        }}
        @keyframes creditPulse {{
            0%, 100% {{
                transform: translateY(0);
                opacity: 0.92;
            }}
            50% {{
                transform: translateY(-3px) scale(1.02);
                opacity: 1;
            }}
        }}
        @media (max-width: 900px) {{
            h1 {{
                font-size: 48px;
            }}
            p {{
                font-size: 18px;
            }}
            .hero-credit {{
                font-size: 20px;
            }}
            .intro-video {{
                height: 360px;
            }}
            .video-frame {{
                min-height: 360px;
            }}
            .sound-hint {{
                left: 12px;
                right: 12px;
                bottom: 12px;
                justify-content: center;
                text-align: center;
                font-size: 13px;
            }}
            .sound-boost-btn {{
                right: 12px;
                left: 12px;
                bottom: 68px;
                text-align: center;
            }}
        }}
        </style>
        </head>
        <body>
            <div class="hero">
                <div class="hero-layout">
                    {video_html}
                    <div class="hero-content">
                        <div class="eyebrow">{escape(st.session_state.hero_note)}</div>
                        <h1>{escape(st.session_state.channel_name)} <span>ترصد</span><br>الحدث بصيغة أفخم</h1>
                        <p>{biddya_description}</p>
                        <div class="hero-credit">إعداد: عبدالله بعدين أبو ياسر!</div>
                        <div class="hero-meta">
                            <span class="video-badge">البث المباشر • قناة الجزيرة</span>
                        </div>
                        <div class="hero-actions">
                            <span class="hero-btn primary">الأولوية: {escape(lead_story["priority"])}</span>
                            <span class="hero-btn secondary">القسم: {escape(lead_story["category"])}</span>
                            <button class="hero-btn secondary" type="button" onclick="enableLiveSound()">تعليّة صوت بث الجزيرة</button>
                            <a class="hero-btn secondary" href="{AL_JAZEERA_LIVE_WATCH_URL}" target="_blank" rel="noopener noreferrer">فتح البث على الجزيرة نت</a>
                        </div>
                    </div>
                </div>
            </div>
            <script>
            function enableLiveSound() {{
                const frame = document.querySelector(".intro-video");
                if (!frame) return;
                frame.src = "{get_unmuted_live_embed_url()}";
            }}
            </script>
        </body>
        </html>
        """,
        height=1140,
        scrolling=False,
    )


def render_metrics(news_items: list[dict]) -> None:
    metric_cols = st.columns(4, gap="medium")
    for col, (label, value, delta) in zip(metric_cols, compute_metrics(news_items)):
        with col:
            st.markdown(f"<div class='metric-card' dir='rtl'><div class='metric-label'>{label}</div><div class='metric-value'>{value}</div><div class='metric-delta'>{delta} هذا الأسبوع</div></div>", unsafe_allow_html=True)


def render_news_cards(news_items: list[dict], limit: int = 3) -> None:
    shown = news_items[:limit]
    if not shown:
        st.info("لا توجد أخبار لعرضها بعد.")
        return
    cols = st.columns(len(shown), gap="large")
    for index, item in enumerate(shown):
        with cols[index]:
            st.markdown(
                f"""
                <div class="news-card" dir="rtl">
                    <div class="news-top">
                        <span class="{get_priority_badge_class(item['priority'])}">{escape(item["priority"])}</span>
                        <span class="news-tag">{escape(item["category"])}</span>
                    </div>
                    <div class="news-title">{escape(item["title"])}</div>
                    <div class="news-text">{escape(item["summary"])}</div>
                    <div class="news-time">{escape(item["time"])} • {escape(item["author"])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if is_admin() and st.button("تعديل", key=f"edit_home_card_{item['id']}", use_container_width=True):
                set_editing_news(item["id"])
                st.rerun()


def render_premium_dashboard(published: list[dict]) -> None:
    aljazeera_items = fetch_aljazeera_latest_items()
    left, right = st.columns([1.45, 0.85], gap="large")

    with left:
        st.markdown(
            "<div class='glass-card' dir='rtl'>"
            "<div class='section-title'>آخر الأخبار من قناة الجزيرة</div>"
            "<div class='section-sub'>تحديثات مباشرة من موقع الجزيرة نت داخل بطاقات مستقرة وواضحة.</div>"
            "</div>",
            unsafe_allow_html=True,
        )
        if aljazeera_items:
            card_cols = st.columns(2, gap="medium")
            for index, item in enumerate(aljazeera_items[:4]):
                with card_cols[index % 2]:
                    st.markdown(
                        f"""
                        <div class='news-card' dir='rtl' style='min-height:210px; margin-bottom:10px;'>
                            <div class='news-top'>
                                <span class='news-tag'>الجزيرة نت</span>
                                <span class='{get_priority_badge_class("مباشر")}'>مباشر</span>
                            </div>
                            <div class='news-title'>{escape(item['title'])}</div>
                            <div class='news-time'>آخر أخبار الجزيرة</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                    st.link_button("فتح الخبر", item["url"], use_container_width=True)
        else:
            st.info("تعذر تحميل آخر أخبار الجزيرة حاليًا، وسيعود القسم تلقائيًا عند توفر الاتصال.")

    with right:
        st.markdown(
            "<div class='glass-card' dir='rtl'>"
            "<div class='section-title'>نبض المنصة المحلي</div>"
            "<div class='section-sub'>أهم أخبار بديا ومحافظات الوطن في عرض سريع.</div>"
            "</div>",
            unsafe_allow_html=True,
        )
        local_items = published[:3] if published else DEFAULT_NEWS[:3]
        for item in local_items:
            st.markdown(
                f"<div class='glass-card' dir='rtl' style='margin-bottom:12px;'>"
                f"<div class='news-top'><span class='{get_priority_badge_class(item['priority'])}'>{escape(item['priority'])}</span><span class='news-tag'>{escape(item['category'])}</span></div>"
                f"<div class='news-title' style='font-size:19px;'>{escape(item['title'])}</div>"
                f"<div class='news-time'>{escape(item['time'])}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )
            if is_admin() and st.button("تعديل", key=f"edit_pulse_{item['id']}", use_container_width=True):
                set_editing_news(item["id"])
                st.rerun()
        st.markdown(
            "<div class='glass-card' dir='rtl'>"
            "<div class='section-title'>جدول النشرات</div>"
            "<div class='section-sub'>المواعيد اليومية بشكل مرتب وسريع.</div>"
            "</div>",
            unsafe_allow_html=True,
        )
        render_schedule_strip()


def render_director_spotlight() -> None:
    director_photo = get_director_photo_path()
    if not director_photo:
        return
    st.markdown("<div style='height: 22px'></div>", unsafe_allow_html=True)
    st.markdown(
        """
        <style>
        .director-spotlight {
            position: relative;
            overflow: hidden;
            border-radius: 28px;
            border: 1px solid rgba(255,255,255,0.08);
            background: #05070b;
            box-shadow: 0 24px 60px rgba(0,0,0,0.24);
        }
        .director-spotlight img {
            display: block;
            width: 100%;
            max-height: 720px;
            object-fit: cover;
        }
        .director-overlay {
            position: absolute;
            right: 0;
            left: 0;
            bottom: 0;
            padding: 28px 24px;
            background: linear-gradient(180deg, rgba(0,0,0,0.04), rgba(0,0,0,0.78));
            text-align: center;
        }
        .director-title {
            color: #ffffff;
            font-size: 34px;
            font-weight: 900;
            margin-bottom: 10px;
            line-height: 1.6;
        }
        .director-name {
            color: #ef4444;
            font-size: 30px;
            font-weight: 900;
            line-height: 1.8;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    photo_data_uri = build_data_uri(director_photo)
    st.markdown(
        f"""
        <div class='director-spotlight' dir='rtl'>
            <img src='{photo_data_uri}' alt='المدير العام' />
            <div class='director-overlay'>
                <div class='director-title'>المدير العام لمنصة بديا الإعلامية</div>
                <div class='director-name'>(عبدالله بعدين أبو ياسر)</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_schedule_strip() -> None:
    items_html = "".join(
        f"<div class='timeline-item' dir='rtl'><div class='timeline-time'>{escape(time_value)}</div><div class='timeline-title'>{escape(title)}</div><div class='timeline-status'>{escape(status)}</div></div>"
        for time_value, title, status in DEFAULT_SCHEDULE
    )
    st.markdown(f"<div class='timeline-strip' dir='rtl'>{items_html}</div>", unsafe_allow_html=True)


def render_home_page() -> None:
    published = get_published_news()
    render_live_datetime_bar()
    render_breaking_ticker()
    render_hero(published)
    render_metrics(published)
    st.markdown("<div style='height: 20px'></div>", unsafe_allow_html=True)
    render_premium_dashboard(published)
    render_director_spotlight()
    st.markdown("<div class='section-title' dir='rtl'>واجهة الأخبار الرئيسية</div><div class='section-sub' dir='rtl'>أبرز القصص المنشورة داخل منصتك مع تنسيق مؤسسي أكثر ثراءً.</div>", unsafe_allow_html=True)
    render_news_cards(published, limit=min(3, len(published)))
    st.markdown("<div style='height: 20px'></div>", unsafe_allow_html=True)

    sections = get_sections(published)
    left, center, right = st.columns([1.2, 1, 1], gap="large")
    with left:
        st.markdown("<div class='glass-card' dir='rtl'><div class='section-title'>آخر المستجدات</div><div class='section-sub'>قائمة حيّة من الأخبار المنشورة داخل المنصة.</div>", unsafe_allow_html=True)
        for item in published[:6]:
            st.markdown(f"<div class='list-item' dir='rtl'><strong>{escape(item['priority'])}</strong> • {escape(item['title'])}</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
    with center:
        st.markdown("<div class='glass-card' dir='rtl'><div class='section-title'>أقسام التغطية</div><div class='section-sub'>تتحدث تلقائيًا حسب الأخبار المنشورة.</div><div class='chip-grid'>", unsafe_allow_html=True)
        for section in sections:
            st.markdown(f"<div class='chip-card' dir='rtl' style='box-shadow: inset 0 0 0 1px {section['color']}33;'><div class='chip-name'>{section['name']}</div><div class='chip-count'>{section['count']}</div></div>", unsafe_allow_html=True)
        st.markdown("</div></div>", unsafe_allow_html=True)
    with right:
        st.markdown("<div class='glass-card' dir='rtl'><div class='section-title'>جدول النشرات</div><div class='section-sub'>جدول يومي للبثوص والموجزات.</div>", unsafe_allow_html=True)
        render_schedule_strip()
        st.markdown("</div>", unsafe_allow_html=True)


def render_news_page() -> None:
    published = get_published_news()
    st.markdown("<div class='section-title' dir='rtl'>صفحة الأخبار</div><div class='section-sub' dir='rtl'>جميع الأخبار المنشورة مع أدوات إدارة للمستخدمين المصرح لهم.</div>", unsafe_allow_html=True)
    if not published:
        st.info("لا توجد أخبار منشورة حاليًا.")
        return
    for item in published:
        st.markdown(f"<div class='news-card' dir='rtl' style='margin-bottom:14px;'><div class='news-top'><span class='{get_priority_badge_class(item['priority'])}'>{escape(item['priority'])}</span><span class='news-tag'>{escape(item['category'])}</span></div><div class='news-title'>{escape(item['title'])}</div><div class='news-text'>{escape(item['summary'])}</div><div class='news-time'>{escape(item['time'])} • {escape(item['author'])}</div></div>", unsafe_allow_html=True)
        action_cols = st.columns(3 if is_admin() else (2 if can_manage_news() else 1))
        if is_admin():
            with action_cols[0]:
                if st.button("تعديل", key=f"edit_news_{item['id']}", use_container_width=True):
                    set_editing_news(item["id"])
                    st.rerun()
            with action_cols[1]:
                if st.button("حذف", key=f"delete_news_{item['id']}", use_container_width=True):
                    delete_news(item["id"])
                    st.rerun()
        if can_manage_news():
            with action_cols[-1]:
                if st.button("أرشفة", key=f"archive_{item['id']}", use_container_width=True):
                    archive_news(item["id"])
                    st.rerun()


def render_live_page() -> None:
    breaking_items = build_breaking_items()[:5]
    channels_html = "".join(
        f"""
        <a class="quick-link" href="{escape(channel['url'], quote=True)}" target="_blank" rel="noopener noreferrer">
            <strong>{escape(channel['name'])}</strong>
            <span>{escape(channel['focus'])}</span>
        </a>
        """
        for channel in PALESTINE_LIVE_CHANNELS
    )
    components.html(
        f"""
        <html dir="rtl">
        <head>
        <style>
        body {{
            margin: 0;
            background: transparent;
            font-family: Cairo, sans-serif;
            color: #0f172a;
        }}
        .live-page {{
            display: grid;
            gap: 18px;
        }}
        .live-stage {{
            padding: 16px;
            border-radius: 30px;
            border: 1px solid rgba(15,23,42,0.08);
            background:
                radial-gradient(circle at top left, rgba(239,68,68,0.06), transparent 24%),
                linear-gradient(180deg, rgba(255,255,255,0.98), rgba(248,250,252,0.94));
            box-shadow: 0 22px 60px rgba(15,23,42,0.08);
        }}
        .live-frame {{
            position: relative;
            overflow: hidden;
            border-radius: 26px;
            min-height: 620px;
            border: 1px solid rgba(15,23,42,0.08);
            background: #ffffff;
        }}
        .live-video {{
            width: 100%;
            height: 620px;
            border: 0;
            display: block;
        }}
        .live-head {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 14px;
            flex-wrap: wrap;
            margin-bottom: 16px;
        }}
        .live-pill {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 10px 16px;
            border-radius: 999px;
            background: #dc2626;
            border: 1px solid #dc2626;
            color: #ffffff;
            font-size: 13px;
            font-weight: 800;
        }}
        .live-title {{
            font-size: 34px;
            font-weight: 900;
            margin: 0;
            color: #0f172a;
        }}
        .live-sub {{
            margin: 8px 0 0 0;
            color: #475569;
            font-size: 16px;
            line-height: 1.8;
        }}
        .live-grid {{
            display: grid;
            grid-template-columns: minmax(0, 1.45fr) minmax(320px, 0.85fr);
            gap: 18px;
        }}
        .live-side {{
            padding: 22px;
            border-radius: 26px;
            border: 1px solid rgba(15,23,42,0.08);
            background: rgba(255,255,255,0.96);
            box-shadow: 0 18px 50px rgba(15,23,42,0.08);
        }}
        .side-title {{
            font-size: 24px;
            font-weight: 900;
            margin: 0 0 10px 0;
            color: #0f172a;
        }}
        .side-sub {{
            color: #64748b;
            font-size: 14px;
            margin-bottom: 14px;
        }}
        .breaking-item {{
            padding: 14px 0;
            border-bottom: 1px solid rgba(15,23,42,0.08);
            color: #334155;
            line-height: 1.8;
            font-size: 15px;
            font-weight: 700;
        }}
        .quick-link {{
            display: block;
            text-decoration: none;
            padding: 14px 16px;
            border-radius: 18px;
            color: #0f172a;
            margin-bottom: 12px;
            background: linear-gradient(180deg, rgba(255,255,255,1), rgba(248,250,252,1));
            border: 1px solid rgba(15,23,42,0.08);
        }}
        .quick-link strong {{
            display: block;
            margin-bottom: 6px;
            font-size: 16px;
        }}
        .quick-link span {{
            color: #64748b;
            font-size: 13px;
        }}
        @media (max-width: 980px) {{
            .live-grid {{ grid-template-columns: 1fr; }}
            .live-video {{ height: 420px; }}
            .live-frame {{ min-height: 420px; }}
            .live-title {{ font-size: 28px; }}
        }}
        </style>
        </head>
        <body>
            <div class="live-page">
                <div class="live-stage">
                    <div class="live-head">
                        <div>
                            <div class="live-pill">LIVE • قناة الجزيرة • بث مباشر</div>
                            <h1 class="live-title">صفحة الفيديوهات المباشرة</h1>
                            <p class="live-sub">مشاهدة البث الحي في مساحة مستقلة وواضحة، مع متابعة سريعة لآخر العناوين والروابط المرتبطة بالتغطية.</p>
                        </div>
                        <a class="quick-link" href="{AL_JAZEERA_LIVE_WATCH_URL}" target="_blank" rel="noopener noreferrer" style="min-width:220px; margin-bottom:0;">
                            <strong>فتح المصدر الرسمي</strong>
                            <span>الجزيرة نت • صفحة البث الحي</span>
                        </a>
                    </div>
                    <div class="live-grid">
                        <div class="live-frame">
                            {build_live_stream_embed("live-video", "البث المباشر لقناة الجزيرة")}
                        </div>
                        <div class="live-side">
                            <div class="side-title">العاجل الآن</div>
                            <div class="side-sub">أحدث عناوين المتابعة السريعة داخل المنصة.</div>
                            {"".join(f"<div class='breaking-item'>{escape(item['title'])}</div>" for item in breaking_items)}
                            <div style="height:12px;"></div>
                            <a class="quick-link" href="{AL_JAZEERA_HOME_URL}" target="_blank" rel="noopener noreferrer">
                                <strong>آخر أخبار الجزيرة</strong>
                                <span>انتقال سريع إلى موقع الجزيرة نت</span>
                            </a>
                            <a class="quick-link" href="{AL_JAZEERA_LIVE_WATCH_URL}" target="_blank" rel="noopener noreferrer">
                                <strong>مشاهدة في نافذة مستقلة</strong>
                                <span>للصوت والتحكم الكاملين عند الحاجة</span>
                            </a>
                        </div>
                    </div>
                    <div class="live-side" style="margin-top:18px;">
                        <div class="side-title">قنوات تبث عن فلسطين</div>
                        <div class="side-sub">روابط سريعة لأبرز القنوات التي تتابع أخبار فلسطين وتغطيها بشكل مباشر أو مستمر.</div>
                        {channels_html}
                    </div>
                </div>
            </div>
        </body>
        </html>
        """,
        height=860,
        scrolling=False,
    )


def render_archive_page() -> None:
    archived = get_archived_news()
    st.markdown("<div class='section-title' dir='rtl'>الأرشيف</div><div class='section-sub' dir='rtl'>المواد المؤرشفة والمنشورات السابقة المحفوظة للرجوع إليها.</div>", unsafe_allow_html=True)
    if not archived:
        st.info("لا توجد مواد مؤرشفة حاليًا.")
        return
    for item in archived:
        st.markdown(f"<div class='archive-card' dir='rtl' style='margin-bottom:14px;'><div class='news-top'><span class='{get_priority_badge_class(item['status'])}'>{escape(item['status'])}</span><span class='news-tag'>{escape(item['category'])}</span></div><div class='news-title'>{escape(item['title'])}</div><div class='news-text'>{escape(item['summary'])}</div><div class='news-time'>{escape(item['time'])} • {escape(item['author'])}</div></div>", unsafe_allow_html=True)
        action_cols = st.columns(3 if is_admin() else (2 if can_manage_news() else 1))
        if is_admin():
            with action_cols[0]:
                if st.button("تعديل", key=f"edit_archive_{item['id']}", use_container_width=True):
                    set_editing_news(item["id"])
                    st.rerun()
            with action_cols[1]:
                if st.button("حذف", key=f"delete_archive_{item['id']}", use_container_width=True):
                    delete_news(item["id"])
                    st.rerun()
        if can_manage_news():
            with action_cols[-1]:
                if st.button("إعادة للنشر", key=f"restore_{item['id']}", use_container_width=True):
                    restore_news(item["id"])
                    st.rerun()


def render_editors_page() -> None:
    if not is_admin():
        st.warning("هذه الصفحة متاحة لمدير غرفة الأخبار فقط.")
        return
    st.markdown("<div class='section-title' dir='rtl'>المحررون والصلاحيات</div><div class='section-sub' dir='rtl'>عرض سريع لأنواع المستخدمين والصفحات المتاحة لكل دور.</div>", unsafe_allow_html=True)
    cols = st.columns(3, gap="large")
    role_data = [
        ("viewer", "مستخدم متابعة", "يستطيع تصفح الرئيسية، الأخبار، والأرشيف فقط."),
        ("editor", "محرر", "يستطيع إضافة الأخبار وأرشفتها ومتابعة الصفحات العامة."),
        ("admin", "مدير غرفة الأخبار", "يستطيع إدارة الهوية، الصلاحيات العملية، وإعادة البيانات الافتراضية."),
    ]
    for col, (role_key, role_name, role_text) in zip(cols, role_data):
        with col:
            pages = "، ".join(ROLE_PAGES[role_key])
            st.markdown(f"<div class='role-card' dir='rtl'><div class='role-name'>{role_name}</div><div class='role-badge'>الدور: {role_key}</div><div class='role-text' style='margin-top:16px;'>{role_text}</div><div class='news-time'>الصفحات المتاحة: {pages}</div></div>", unsafe_allow_html=True)
    st.markdown("<div style='height: 16px'></div>", unsafe_allow_html=True)
    st.dataframe([{"username": username, "role": data["role"], "label": data["label"]} for username, data in USERS.items()], use_container_width=True, hide_index=True)


def render_footer() -> None:
    visitor_count = get_visitor_counter()["count"]
    st.markdown(
        f"""
        <div class='footer-box' dir='rtl'>
            <div class='section-title' style='margin-bottom: 18px; font-size: 30px;'>{escape(st.session_state.channel_name)}</div>
            <div style='display:flex; gap:16px; justify-content:center; align-items:stretch; flex-wrap:wrap;'>
                <div style='min-width:240px; padding:18px 22px; border-radius:18px; background:#111827; border:1px solid rgba(255,255,255,0.08);'>
                    <div style='font-size:14px; color:#cbd5e1; margin-bottom:8px; font-weight:700;'>الإدارة</div>
                    <div style='font-size:22px; color:#ef4444; line-height:1.8; font-weight:900; letter-spacing:0.2px;'>Abdallah Badeen</div>
                </div>
                <div style='min-width:240px; padding:18px 22px; border-radius:18px; background:#111827; border:1px solid rgba(255,255,255,0.08);'>
                    <div style='font-size:14px; color:#cbd5e1; margin-bottom:8px; font-weight:700;'>عدد زوار الموقع</div>
                    <div style='font-size:28px; color:#ffffff; line-height:1.4; font-weight:900;'>{visitor_count}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_active_page() -> None:
    page = st.session_state.active_page
    if page == "الرئيسية":
        render_home_page()
    elif page == "البث المباشر":
        render_live_page()
    elif page == "الأخبار":
        render_news_page()
    elif page == "الأرشيف":
        render_archive_page()
    elif page == "المحررون":
        render_editors_page()


def main() -> None:
    initialize_state()
    render_styles()
    render_intro_screen()
    render_sidebar()
    render_topbar()
    render_active_page()
    render_footer()


if __name__ == "__main__":
    main()
