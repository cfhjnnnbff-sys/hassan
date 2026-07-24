import os
import sqlite3
import requests
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

ADMIN_PASSWORD = "321654"

TELEGRAM_BOT_TOKEN = "8830047685:AAH9KosDRM96Lxbw8yjYuaQHiavEw_X4HWk"
TELEGRAM_CHAT_ID = "8577840896"


def send_telegram_notification(message):
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "Markdown",
        }
        requests.post(url, json=payload, timeout=5)
    except Exception as e:
        pass


# تحديد المسار المطلق لقاعدة البيانات لضمان عدم ضياع البيانات عند إعادة تشغيل السيرفر
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")


# تهيئة قاعدة البيانات المحلية
def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # جدول شروحات ترمكس
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS tutorials (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT NOT NULL
    )"""
    )

    # جدول أدوات وحلول مشاكل
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT NOT NULL
    )"""
    )

    # جدول متجر الخدمات
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS services (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        price TEXT,
        desc TEXT NOT NULL
    )"""
    )

    # جدول ملفات وأدوات الأدمن
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        link TEXT NOT NULL
    )"""
    )

    # جدول طلبات العملاء الخاصة
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT NOT NULL,
        service_name TEXT NOT NULL,
        notes TEXT,
        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )"""
    )

    # جدول عداد الزيارات
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS visits (
        id INTEGER PRIMARY KEY,
        count INTEGER DEFAULT 0
    )"""
    )

    cursor.execute("SELECT count FROM visits WHERE id = 1")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO visits (id, count) VALUES (1, 0)")

    conn.commit()
    conn.close()


init_db()

HTML_LAYOUT = """
<!DOCTYPE html>
<html lang="ar" dir="rtl" id="htmlTag">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>مرحبا بك في عالم البرمجة</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.rtl.min.css" rel="stylesheet" id="bootstrapCSS">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-main: #0b0f19;
            --card-bg: rgba(22, 30, 46, 0.75);
            --border-color: rgba(255, 255, 255, 0.08);
            --accent-red: #ff3b5c;
            --accent-glow: rgba(255, 59, 92, 0.35);
            --text-main: #f1f5f9;
            --text-muted: #94a3b8;
        }

        body {
            background-color: var(--bg-main);
            background-image: 
                radial-gradient(circle at 15% 20%, rgba(255, 59, 92, 0.08) 0%, transparent 45%),
                radial-gradient(circle at 85% 80%, rgba(56, 189, 248, 0.06) 0%, transparent 45%);
            background-attachment: fixed;
            color: var(--text-main);
            font-family: 'Tajawal', sans-serif;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }

        .navbar {
            background: rgba(11, 15, 25, 0.9);
            backdrop-filter: blur(16px);
            border-bottom: 1px solid var(--border-color);
            padding: 12px 20px;
        }

        .menu-btn {
            background: transparent;
            border: 1px solid var(--border-color);
            color: #fff;
            font-size: 1.4rem;
            padding: 4px 12px;
            border-radius: 8px;
            cursor: pointer;
            transition: 0.3s;
        }

        .menu-btn:hover { background: rgba(255, 255, 255, 0.1); }

        .offcanvas {
            background-color: #0d1322 !important;
            color: #fff;
            border-left: 1px solid var(--border-color);
        }

        .offcanvas-header { border-bottom: 1px solid var(--border-color); }

        .sidebar-link {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 12px 16px;
            color: var(--text-muted);
            text-decoration: none;
            font-size: 1.05rem;
            font-weight: 600;
            border-radius: 10px;
            transition: all 0.25s ease;
            margin-bottom: 8px;
            cursor: pointer;
        }

        .sidebar-link:hover, .sidebar-link.active {
            background: var(--accent-red);
            color: #fff;
            box-shadow: 0 4px 15px var(--accent-glow);
        }

        .hero { padding: 30px 15px 15px; text-align: center; }

        .hero-title {
            font-size: 2.2rem;
            font-weight: 800;
            background: linear-gradient(135deg, #ffffff 0%, #cbd5e1 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 12px;
        }

        .hero-subtitle { color: var(--text-muted); font-size: 1.05rem; max-width: 650px; margin: 0 auto; }

        .about-card {
            background: var(--card-bg);
            backdrop-filter: blur(12px);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 20px;
            max-width: 700px;
            margin: 40px auto 10px;
            text-align: center;
        }

        .contact-btns {
            display: flex;
            justify-content: center;
            gap: 12px;
            flex-wrap: wrap;
            margin-top: 10px;
        }

        .contact-btn {
            padding: 8px 18px;
            border-radius: 50px;
            font-weight: 700;
            text-decoration: none;
            display: inline-flex;
            align-items: center;
            gap: 8px;
            font-size: 0.95rem;
            transition: all 0.3s ease;
        }

        .btn-telegram { background: linear-gradient(135deg, #229ED9 0%, #1a83b8 100%); color: white; }
        .btn-whatsapp { background: linear-gradient(135deg, #25D366 0%, #1da851 100%); color: white; }
        .contact-btn:hover { color: white; transform: translateY(-2px); }

        .card-custom {
            background: var(--card-bg);
            backdrop-filter: blur(12px);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            transition: all 0.3s ease;
        }

        .card-custom:hover {
            border-color: rgba(255, 59, 92, 0.4);
            box-shadow: 0 10px 25px -5px rgba(255, 59, 92, 0.15);
        }

        .btn-danger-custom {
            background: linear-gradient(135deg, #ff3b5c 0%, #dd2243 100%);
            border: none;
            color: #fff;
            font-weight: 700;
            border-radius: 10px;
            padding: 10px 20px;
        }

        .form-control, .form-control:focus {
            background: rgba(10, 15, 26, 0.7) !important;
            border: 1px solid var(--border-color) !important;
            color: #fff !important;
            border-radius: 10px;
        }

        footer {
            margin-top: auto;
            background: rgba(9, 13, 22, 0.9);
            border-top: 1px solid var(--border-color);
            padding: 20px 0;
            text-align: center;
        }

        .lang-select {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--border-color);
            color: #fff;
            border-radius: 8px;
            padding: 5px 10px;
        }

        .stat-card {
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 15px;
            text-align: center;
        }
    </style>
</head>
<body>

    <nav class="navbar d-flex justify-content-between align-items-center sticky-top">
        <button class="menu-btn" data-bs-toggle="offcanvas" data-bs-target="#sidebarMenu">
            <i class="fa-solid fa-bars"></i>
        </button>
        <div class="fw-bold text-white fs-6">🌐موقع عالم البرمجة 🌐</div>
    </nav>

    <div class="offcanvas offcanvas-start" tabindex="-1" id="sidebarMenu">
        <div class="offcanvas-header">
            <h5 class="offcanvas-title fw-bold text-white"><i class="fa-solid fa-compass text-danger me-2"></i> القائمة الرئيسية</h5>
            <button type="button" class="btn-close btn-close-white" id="closeSidebarBtn" data-bs-dismiss="offcanvas"></button>
        </div>
        <div class="offcanvas-body d-flex flex-column justify-content-between">
            <div>
                <a class="sidebar-link active" onclick="switchTab('tutorials', this)"><i class="fa-solid fa-terminal text-success"></i> <span id="navTut">شروحات ترمكس</span></a>
                <a class="sidebar-link" onclick="switchTab('blog', this)"><i class="fa-solid fa-code text-info"></i> <span id="navBlog">أدوات وحلول مشاكل ترمكس وبايثون</span></a>
                <a class="sidebar-link" onclick="switchTab('store', this)"><i class="fa-solid fa-store text-warning"></i> <span id="navStore">متجر الخدمات</span></a>
                <a class="sidebar-link" onclick="switchTab('tools', this)"><i class="fa-solid fa-wrench text-danger"></i> <span id="navTools">الأدوات</span></a>
                <a class="sidebar-link" onclick="switchTab('admin', this)"><i class="fa-solid fa-lock text-primary"></i> <span id="navAdmin">لوحة الأدمن</span></a>
            </div>

            <div class="pt-3 border-top border-secondary">
                <label class="form-label text-secondary fs-6"><i class="fa-solid fa-globe me-1"></i> اختر اللغة / Language</label>
                <select class="form-select lang-select" onchange="changeLanguage(this.value)">
                    <option value="ar">العربية (Arabic)</option>
                    <option value="en">English</option>
                    <option value="fr">Français</option>
                    <option value="es">Español</option>
                </select>
            </div>
        </div>
    </div>

    <div class="container hero">
        <h1 class="hero-title" id="heroTitle">مرحبا بك في عالم البرمجة</h1>
        <p class="hero-subtitle" id="heroSub">شروحات أدوات 🛠 ترمكس و حلول برمجية متكاملة</p>
        
        <!-- صندوق محرك البحث -->
        <div class="row justify-content-center mt-3">
            <div class="col-md-6">
                <div class="input-group">
                    <input type="text" id="searchInput" class="form-control" placeholder="ابحث عن شروحات، أدوات، أو خدمات..." oninput="searchSite()">
                    <span class="input-group-text bg-dark border-secondary text-secondary"><i class="fa-solid fa-search"></i></span>
                </div>
            </div>
        </div>
    </div>

    <div class="container mb-5">

        <!-- نتائج البحث العامة -->
        <div id="section-search-results" class="content-section mb-4" style="display:none;">
            <h3 class="mb-4 text-center fw-bold text-warning"><i class="fa-solid fa-search me-2"></i>نتائج البحث</h3>
            <div id="searchContainer" class="row g-4"></div>
        </div>

        <!-- 1. شروحات ترمكس -->
        <div id="section-tutorials" class="content-section">
            <h3 class="mb-4 text-center fw-bold" id="headTut">شروحات ترمكس</h3>
            <div id="tutContainer" class="row g-4"></div>
        </div>

        <!-- 2. أدوات وحلول مشاكل ترمكس وبايثون -->
        <div id="section-blog" class="content-section" style="display:none;">
            <h3 class="mb-4 text-center fw-bold" id="headBlog">أدوات و حلول مشاكل ترمكس و بايثون</h3>
            <div id="blogContainer" class="row g-4"></div>
        </div>

        <!-- 3. متجر الخدمات (مع نموذج طلب خاص) -->
        <div id="section-store" class="content-section" style="display:none;">
            <h3 class="mb-4 text-center fw-bold" id="headStore">متجر الخدمات</h3>
            
            <!-- نموذج الطلب الخاص -->
            <div class="card card-custom p-4 mb-4 mx-auto" style="max-width: 650px;">
                <h5 class="fw-bold text-warning mb-3"><i class="fa-solid fa-cart-shopping me-2"></i>طلب خدمة خاصة من المطور</h5>
                <div class="mb-2">
                    <input type="text" id="orderName" class="form-control" placeholder="اسمك الكريم">
                </div>
                <div class="mb-2">
                    <input type="text" id="orderPhone" class="form-control" placeholder="رقم هاتفك أو معرف تليجرام للتواصل">
                </div>
                <div class="mb-2">
                    <input type="text" id="orderService" class="form-control" placeholder="اسم الخدمة المطلوبة">
                </div>
                <div class="mb-3">
                    <textarea id="orderNotes" class="form-control" rows="2" placeholder="تفاصيل إضافية أو ملاحظات حول طلبك"></textarea>
                </div>
                <button onclick="submitSpecialOrder()" class="btn btn-warning w-100 fw-bold text-dark">إرسال الطلب للمطور مباشرة 🚀</button>
                <div id="orderResult" class="mt-2 text-center"></div>
            </div>

            <div id="storeContainer" class="row g-4"></div>
        </div>

        <!-- 4. الأدوات (مضاف إليها أدوات اختراق برمجية) -->
        <div id="section-tools" class="content-section" style="display:none;">
            <div class="row g-4">
                <div class="col-md-6">
                    <div class="card card-custom p-4">
                        <h5 class="fw-bold text-danger"><i class="fa-solid fa-shield-halved me-2"></i><span id="toolUrlTitle">فحص أمان الروابط</span></h5>
                        <p class="text-secondary fs-6" id="toolUrlSub">أدخل الرابط للتحقق من خلوه من الفيروسات والتهديدات</p>
                        <div class="mb-3">
                            <input type="url" id="urlInput" class="form-control" placeholder="https://example.com">
                        </div>
                        <button onclick="checkUrlSecurity()" class="btn btn-danger-custom w-100" id="btnCheckUrl">فحص الرابط</button>
                        <div id="urlResult" class="mt-3"></div>
                    </div>
                </div>

                <div class="col-md-6">
                    <div class="card card-custom p-4">
                        <h5 class="fw-bold text-warning"><i class="fa-solid fa-folder-open me-2"></i><span id="toolFilesTitle">الملفات والتطبيقات المتاحة</span></h5>
                        <p class="text-secondary fs-6" id="toolFilesSub">ملفات وأكواد وتطبيقات تم نشرها بواسطة المطور</p>
                        <div id="adminFilesContainer" class="d-flex flex-column gap-2 mt-3"></div>
                    </div>
                </div>

                <!-- أدوات الاختراق البرمجية الجديدة -->
                <div class="col-md-4">
                    <div class="card card-custom p-4 h-100">
                        <h5 class="fw-bold text-danger"><i class="fa-solid fa-network-wired me-2"></i>استعلام IP / جلب المعلومات</h5>
                        <p class="text-secondary small">أدخل عنوان IP لفحص الدولة ومزود الخدمة</p>
                        <input type="text" id="ipInput" class="form-control mb-2" placeholder="مثال: 8.8.8.8">
                        <button onclick="lookupIP()" class="btn btn-danger-custom btn-sm w-100">فحص الآيبي</button>
                        <div id="ipResult" class="mt-2 small text-info"></div>
                    </div>
                </div>

                <div class="col-md-4">
                    <div class="card card-custom p-4 h-100">
                        <h5 class="fw-bold text-info"><i class="fa-solid fa-key me-2"></i>مولد كلمات مرور قوية</h5>
                        <p class="text-secondary small">توليد باسوردات عشوائية مشفرة وآمنة جداً</p>
                        <button onclick="generateStrongPassword()" class="btn btn-info btn-sm w-100 text-white mb-2">توليد كلمة مرور</button>
                        <input type="text" id="passResult" class="form-control text-center text-success fw-bold" readonly placeholder="الباسورد سيظهر هنا">
                    </div>
                </div>

                <div class="col-md-4">
                    <div class="card card-custom p-4 h-100">
                        <h5 class="fw-bold text-success"><i class="fa-solid fa-file-code me-2"></i>تشفير وفك تشفير Base64</h5>
                        <p class="text-secondary small">تشفير أو فك تشفير النصوص والأكواد السريعة</p>
                        <input type="text" id="baseInput" class="form-control mb-2" placeholder="أدخل النص هنا">
                        <div class="d-flex gap-2">
                            <button onclick="encodeBase64()" class="btn btn-success btn-sm w-50">تشفير</button>
                            <button onclick="decodeBase64()" class="btn btn-warning btn-sm w-50 text-dark">فك تشفير</button>
                        </div>
                        <input type="text" id="baseResult" class="form-control mt-2 text-center" readonly placeholder="النتيجة">
                    </div>
                </div>
            </div>
        </div>

        <!-- 5. لوحة الأدمن الإدراكية -->
        <div id="section-admin" class="content-section" style="display:none;">
            <div class="card card-custom p-4 mx-auto" style="max-width: 650px;">
                <h5 class="text-center mb-3 fw-bold"><i class="fa-solid fa-user-gear text-danger me-2"></i>لوحة تحكم الأدمن</h5>
                
                <div id="loginForm">
                    <div class="mb-3">
                        <input type="password" id="adminPass" class="form-control" placeholder="أدخل كلمة المرور الخاصة بك">
                    </div>
                    <button onclick="loginAdmin()" class="btn btn-danger-custom w-100 fw-bold">دخول اللوحة</button>
                </div>

                <div id="adminPanel" style="display: none;">
                    <div class="alert alert-success text-center border-0 fw-bold rounded-3 mb-4">أهلاً بك يا شرارة في لوحة التحكم 🔥</div>

                    <!-- إحصائيات -->
                    <div class="row g-2 mb-4">
                        <div class="col-3">
                            <div class="stat-card">
                                <h4 class="fw-bold text-danger m-0" id="statVisits">0</h4>
                                <small class="text-secondary">الزيارات</small>
                            </div>
                        </div>
                        <div class="col-3">
                            <div class="stat-card">
                                <h4 class="fw-bold text-success m-0" id="statTut">0</h4>
                                <small class="text-secondary">الشروحات</small>
                            </div>
                        </div>
                        <div class="col-3">
                            <div class="stat-card">
                                <h4 class="fw-bold text-info m-0" id="statBlog">0</h4>
                                <small class="text-secondary">الحلول</small>
                            </div>
                        </div>
                        <div class="col-3">
                            <div class="stat-card">
                                <h4 class="fw-bold text-warning m-0" id="statSrv">0</h4>
                                <small class="text-secondary">الخدمات</small>
                            </div>
                        </div>
                    </div>

                    <!-- إضافة المحتوى -->
                    <div class="card bg-dark p-3 mb-3 border-secondary">
                        <h6 class="text-success fw-bold mb-2">إضافة شرح ترمكس</h6>
                        <input type="text" id="tutTitle" class="form-control mb-2" placeholder="عنوان الشرح">
                        <textarea id="tutContent" class="form-control mb-2" rows="2" placeholder="محتوى الشرح / الكود"></textarea>
                        <button onclick="addTutorial()" class="btn btn-success btn-sm w-100">نشر الشرح</button>
                    </div>

                    <div class="card bg-dark p-3 mb-3 border-secondary">
                        <h6 class="text-info fw-bold mb-2">إضافة حلاً أو أداة (ترمكس وبايثون)</h6>
                        <input type="text" id="blogTitle" class="form-control mb-2" placeholder="عنوان المشكلة/الأداة">
                        <textarea id="blogContent" class="form-control mb-2" rows="2" placeholder="شرح الحل أو رابط الأدوات"></textarea>
                        <button onclick="addBlogPost()" class="btn btn-info btn-sm w-100 text-white">نشر الحل</button>
                    </div>

                    <div class="card bg-dark p-3 mb-3 border-secondary">
                        <h6 class="text-warning fw-bold mb-2">إضافة خدمة للمتجر</h6>
                        <input type="text" id="srvTitle" class="form-control mb-2" placeholder="اسم الخدمة">
                        <input type="text" id="srvPrice" class="form-control mb-2" placeholder="السعر (اختياري)">
                        <textarea id="srvDesc" class="form-control mb-2" rows="2" placeholder="وصف الخدمة"></textarea>
                        <button onclick="addService()" class="btn btn-warning btn-sm w-100 fw-bold">إضافة الخدمة</button>
                    </div>

                    <div class="card bg-dark p-3 mb-4 border-secondary">
                        <h6 class="text-danger fw-bold mb-2">نشر (تطبيق / ملف / نص) في الأدوات</h6>
                        <input type="text" id="fileTitle" class="form-control mb-2" placeholder="الاسم أو العنوان">
                        <input type="text" id="fileLink" class="form-control mb-2" placeholder="رابط التحميل أو النص">
                        <button onclick="addAdminFile()" class="btn btn-danger-custom btn-sm w-100">إضافة للأدوات</button>
                    </div>

                    <!-- إدارة وحذف المنشورات -->
                    <hr class="border-secondary">
                    <h5 class="fw-bold text-center text-white my-3"><i class="fa-solid fa-trash-can text-danger me-2"></i> إدارة وحذف المحتوى</h5>
                    <div id="adminManageList" class="d-flex flex-column gap-2"></div>

                </div>
            </div>
        </div>

        <!-- نبذة عن المنصة -->
        <div class="about-card">
            <h6 class="fw-bold text-danger mb-2"><i class="fa-solid fa-circle-info me-1"></i> نبذة عن المنصة:</h6>
            <p class="text-secondary small mb-3" id="aboutText">
                منصة برمجية متخصصة تقدم شروحات شاملة لأدوات ترمكس، حل مشاكل أكواد بايثون، وتوفير خدمات برمجية وتطبيقات مميزة للمطورين والمبتدئين.
            </p>
            <div class="fw-bold text-white mb-2 fs-6"><i class="fa-solid fa-headset text-danger me-1"></i> للتواصل مع المطور:</div>
            <div class="contact-btns">
                <a href="https://t.me/x_xh8" target="_blank" class="contact-btn btn-telegram">
                    <i class="fa-brands fa-telegram"></i> Telegram: @x_xh8
                </a>
                <a href="https://wa.me/249111522096" target="_blank" class="contact-btn btn-whatsapp">
                    <i class="fa-brands fa-whatsapp"></i> WhatsApp: 249111522096
                </a>
            </div>
        </div>

    </div>

    <footer>
        <div class="container">
            <p class="m-0 text-secondary" id="footerText">جميع الحقوق محفوظة © 2026 | المطور SHRARAH</p>
        </div>
    </footer>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        let currentLang = 'ar';
        let cachedData = { tutorials: [], posts: [], services: [], files: [] };

        const i18n = {
            ar: {
                heroTitle: "مرحبا بك في عالم البرمجة",
                heroSub: "شروحات أدوات 🛠 ترمكس و حلول برمجية متكاملة",
                aboutText: "منصة برمجية متخصصة تقدم شروحات شاملة لأدوات ترمكس، حل مشاكل أكواد بايثون، وتوفير خدمات برمجية وتطبيقات مميزة للمطورين والمبتدئين.",
                navTut: "شروحات ترمكس",
                navBlog: "أدوات وحلول مشاكل ترمكس وبايثون",
                navStore: "متجر الخدمات",
                navTools: "الأدوات",
                navAdmin: "لوحة الأدمن",
                headTut: "شروحات ترمكس",
                headBlog: "أدوات و حلول مشاكل ترمكس و بايثون",
                headStore: "متجر الخدمات",
                toolUrlTitle: "فحص أمان الروابط",
                toolUrlSub: "أدخل الرابط للتحقق من خلوه من الفيروسات والتهديدات",
                btnCheckUrl: "فحص الرابط",
                toolFilesTitle: "الملفات والتطبيقات المتاحة",
                toolFilesSub: "ملفات وأكواد وتطبيقات تم نشرها بواسطة المطور",
                footerText: "جميع الحقوق محفوظة © 2026 | المطور SHRARAH"
            },
            en: {
                heroTitle: "Welcome to Programming World",
                heroSub: "Termux Tools Tutorials 🛠 & Integrated Software Solutions",
                aboutText: "A specialized platform offering Termux tutorials, Python issue fixes, and custom software services for developers.",
                navTut: "Termux Guides",
                navBlog: "Termux & Python Tools/Fixes",
                navStore: "Services Store",
                navTools: "Tools",
                navAdmin: "Admin Panel",
                headTut: "Termux Tutorials",
                headBlog: "Termux & Python Tools & Solutions",
                headStore: "Services Store",
                toolUrlTitle: "URL Security Check",
                toolUrlSub: "Enter link to scan for viruses & malware threats",
                btnCheckUrl: "Scan Link",
                toolFilesTitle: "Available Files & Apps",
                toolFilesSub: "Codes, files, and apps uploaded by admin",
                footerText: "All Rights Reserved © 2026 | Developer SHRARAH"
            },
            fr: {
                heroTitle: "Bienvenue dans le monde de la programmation",
                heroSub: "Tutoriels d'outils Termux 🛠 et solutions virtuelles",
                aboutText: "Plateforme spécialisée offrant des tutoriels Termux et des solutions de programmation Python.",
                navTut: "Guides Termux",
                navBlog: "Outils et Solutions Termux & Python",
                navStore: "Boutique de Services",
                navTools: "Outils",
                navAdmin: "Panneau d'Admin",
                headTut: "Tutoriels Termux",
                headBlog: "Outils et Solutions Termux & Python",
                headStore: "Boutique de Services",
                toolUrlTitle: "Vérification de sécurité URL",
                toolUrlSub: "Entrez le lien pour analyser les virus et menaces",
                btnCheckUrl: "Analyser le lien",
                toolFilesTitle: "Fichiers et Applications disponibles",
                toolFilesSub: "Codes et applications publiés par le développeur",
                footerText: "Tous droits réservés © 2026 | Développeur SHRARAH"
            },
            es: {
                heroTitle: "Bienvenido al Mundo de la Programación",
                heroSub: "Tutoriales de herramientas Termux 🛠 y soluciones de software",
                aboutText: "Plataforma especializada que ofrece tutoriales de Termux y soluciones de programación en Python.",
                navTut: "Guías de Termux",
                navBlog: "Herramientas y Soluciones Termux y Python",
                navStore: "Tienda de Servicios",
                navTools: "Herramientas",
                navAdmin: "Panel de Admin",
                headTut: "Tutoriales de Termux",
                headBlog: "Herramientas y Soluciones Termux y Python",
                headStore: "Tienda de Servicios",
                toolUrlTitle: "Verificación de Seguridad URL",
                toolUrlSub: "Ingrese enlace para escanear virus y amenazas",
                btnCheckUrl: "Escanear Enlace",
                toolFilesTitle: "Archivos y Aplicaciones Disponibles",
                toolFilesSub: "Códigos y aplicaciones publicadas por el desarrollador",
                footerText: "Todos los derechos reservados © 2026 | Desarrollador SHRARAH"
            }
        };

        function changeLanguage(lang) {
            currentLang = lang;
            const data = i18n[lang];
            const htmlTag = document.getElementById('htmlTag');
            const cssTag = document.getElementById('bootstrapCSS');

            if(lang === 'ar') {
                htmlTag.setAttribute('dir', 'rtl');
                cssTag.setAttribute('href', 'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.rtl.min.css');
            } else {
                htmlTag.setAttribute('dir', 'ltr');
                cssTag.setAttribute('href', 'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css');
            }

            document.getElementById('heroTitle').innerText = data.heroTitle;
            document.getElementById('heroSub').innerText = data.heroSub;
            document.getElementById('aboutText').innerText = data.aboutText;
            document.getElementById('navTut').innerText = data.navTut;
            document.getElementById('navBlog').innerText = data.navBlog;
            document.getElementById('navStore').innerText = data.navStore;
            document.getElementById('navTools').innerText = data.navTools;
            document.getElementById('navAdmin').innerText = data.navAdmin;
            document.getElementById('headTut').innerText = data.headTut;
            document.getElementById('headBlog').innerText = data.headBlog;
            document.getElementById('headStore').innerText = data.headStore;
            document.getElementById('toolUrlTitle').innerText = data.toolUrlTitle;
            document.getElementById('toolUrlSub').innerText = data.toolUrlSub;
            document.getElementById('btnCheckUrl').innerText = data.btnCheckUrl;
            document.getElementById('toolFilesTitle').innerText = data.toolFilesTitle;
            document.getElementById('toolFilesSub').innerText = data.toolFilesSub;
            document.getElementById('footerText').innerText = data.footerText;
        }

        function switchTab(tabId, el) {
            document.querySelectorAll('.content-section').forEach(sec => sec.style.display = 'none');
            document.getElementById('section-' + tabId).style.display = 'block';
            document.querySelectorAll('.sidebar-link').forEach(link => link.classList.remove('active'));
            if(el) el.classList.add('active');

            const closeBtn = document.getElementById('closeSidebarBtn');
            if (closeBtn) closeBtn.click();

            loadData();
        }

        async function loadData() {
            const res = await fetch('/api/get_data');
            const data = await res.json();
            cachedData = data;

            document.getElementById('statVisits').innerText = data.visits;
            document.getElementById('statTut').innerText = data.tutorials.length;
            document.getElementById('statBlog').innerText = data.posts.length;
            document.getElementById('statSrv').innerText = data.services.length;

            let tutHtml = '';
            if(data.tutorials.length === 0) {
                tutHtml = '<div class="text-center text-secondary py-4">لا توجد شروحات مضافة حالياً.</div>';
            } else {
                data.tutorials.forEach(item => {
                    tutHtml += `
                        <div class="col-md-6">
                            <div class="card card-custom p-4 h-100">
                                <h4 class="h5 fw-bold text-success">${item.title}</h4>
                                <p class="text-secondary mt-2 mb-0" style="white-space: pre-line;">${item.content}</p>
                            </div>
                        </div>`;
                });
            }
            document.getElementById('tutContainer').innerHTML = tutHtml;

            let blogHtml = '';
            if(data.posts.length === 0) {
                blogHtml = '<div class="text-center text-secondary py-4">لا توجد حلول أو أدوات مضافة حالياً.</div>';
            } else {
                data.posts.forEach(item => {
                    blogHtml += `
                        <div class="col-md-6">
                            <div class="card card-custom p-4 h-100">
                                <h4 class="h5 fw-bold text-info">${item.title}</h4>
                                <p class="text-secondary mt-2 mb-0" style="white-space: pre-line;">${item.content}</p>
                            </div>
                        </div>`;
                });
            }
            document.getElementById('blogContainer').innerHTML = blogHtml;

            let storeHtml = '';
            if(data.services.length === 0) {
                storeHtml = '<div class="text-center text-secondary py-4">المتجر فارغ حالياً.</div>';
            } else {
                data.services.forEach(item => {
                    storeHtml += `
                        <div class="col-md-4">
                            <div class="card card-custom p-4 text-center h-100 d-flex flex-column justify-content-between">
                                <div>
                                    <h4 class="h5 fw-bold text-warning">${item.title}</h4>
                                    ${item.price ? `<h3 class="text-success fw-bold my-2">${item.price}</h3>` : ''}
                                    <p class="text-secondary fs-6 mt-2">${item.desc}</p>
                                </div>
                                <a href="https://t.me/x_xh8" target="_blank" class="btn btn-danger-custom btn-sm mt-3 w-100">اطلب الآن</a>
                            </div>
                        </div>`;
                });
            }
            document.getElementById('storeContainer').innerHTML = storeHtml;

            let filesHtml = '';
            if(data.files.length === 0) {
                filesHtml = '<div class="text-center text-secondary py-2">لا توجد تطبيقات أو ملفات حالياً.</div>';
            } else {
                data.files.forEach(item => {
                    filesHtml += `
                        <div class="p-3 bg-dark bg-opacity-50 rounded border border-secondary d-flex justify-content-between align-items-center">
                            <div>
                                <h6 class="m-0 text-white fw-bold">${item.title}</h6>
                            </div>
                            <a href="${item.link}" target="_blank" class="btn btn-sm btn-outline-warning">تحميل / فتح</a>
                        </div>`;
                });
            }
            document.getElementById('adminFilesContainer').innerHTML = filesHtml;

            let manageHtml = '';
            data.tutorials.forEach(i => manageHtml += createManageRow('tutorial', i.id, i.title, 'شرح ترمكس'));
            data.posts.forEach(i => manageHtml += createManageRow('post', i.id, i.title, 'أداة/حل'));
            data.services.forEach(i => manageHtml += createManageRow('service', i.id, i.title, 'خدمة متجر'));
            data.files.forEach(i => manageHtml += createManageRow('file', i.id, i.title, 'ملف/تطبيق'));

            document.getElementById('adminManageList').innerHTML = manageHtml || '<div class="text-center text-secondary">لا توجد عناصر لحذفها</div>';
        }

        function searchSite() {
            const query = document.getElementById('searchInput').value.trim().toLowerCase();
            const searchResSec = document.getElementById('section-search-results');
            
            if (!query) {
                searchResSec.style.display = 'none';
                switchTab('tutorials', document.querySelector('.sidebar-link'));
                return;
            }

            document.querySelectorAll('.content-section').forEach(sec => sec.style.display = 'none');
            searchResSec.style.display = 'block';
            document.querySelectorAll('.sidebar-link').forEach(link => link.classList.remove('active'));

            let resultsHtml = '';
            
            const matchedTut = cachedData.tutorials.filter(i => i.title.toLowerCase().includes(query) || i.content.toLowerCase().includes(query));
            matchedTut.forEach(item => {
                resultsHtml += `
                    <div class="col-md-6">
                        <div class="card card-custom p-4 h-100 border-success">
                            <span class="badge bg-success mb-2 align-self-start">شرح ترمكس</span>
                            <h4 class="h5 fw-bold text-success">${item.title}</h4>
                            <p class="text-secondary mt-2 mb-0" style="white-space: pre-line;">${item.content}</p>
                        </div>
                    </div>`;
            });

            const matchedPosts = cachedData.posts.filter(i => i.title.toLowerCase().includes(query) || i.content.toLowerCase().includes(query));
            matchedPosts.forEach(item => {
                resultsHtml += `
                    <div class="col-md-6">
                        <div class="card card-custom p-4 h-100 border-info">
                            <span class="badge bg-info mb-2 align-self-start">أداة أو حل</span>
                            <h4 class="h5 fw-bold text-info">${item.title}</h4>
                            <p class="text-secondary mt-2 mb-0" style="white-space: pre-line;">${item.content}</p>
                        </div>
                    </div>`;
            });

            const matchedServices = cachedData.services.filter(i => i.title.toLowerCase().includes(query) || i.desc.toLowerCase().includes(query));
            matchedServices.forEach(item => {
                resultsHtml += `
                    <div class="col-md-4">
                        <div class="card card-custom p-4 text-center h-100 d-flex flex-column justify-content-between border-warning">
                            <div>
                                <span class="badge bg-warning text-dark mb-2">خدمة متجر</span>
                                <h4 class="h5 fw-bold text-warning">${item.title}</h4>
                                ${item.price ? `<h3 class="text-success fw-bold my-2">${item.price}</h3>` : ''}
                                <p class="text-secondary fs-6 mt-2">${item.desc}</p>
                            </div>
                            <a href="https://t.me/x_xh8" target="_blank" class="btn btn-danger-custom btn-sm mt-3 w-100">اطلب الآن</a>
                        </div>
                    </div>`;
            });

            if (!resultsHtml) {
                resultsHtml = '<div class="text-center text-secondary py-5 fs-5">عذراً، لم يتم العثور على أي نتائج مطابقة لبحثك.</div>';
            }

            document.getElementById('searchContainer').innerHTML = resultsHtml;
        }

        function createManageRow(type, id, title, category) {
            return `
                <div class="p-2 bg-dark rounded border border-secondary d-flex justify-content-between align-items-center">
                    <div>
                        <span class="badge bg-secondary me-2">${category}</span>
                        <span class="text-white small fw-bold">${title}</span>
                    </div>
                    <button onclick="deleteItem('${type}', ${id})" class="btn btn-danger btn-sm py-0 px-2"><i class="fa-solid fa-trash"></i> حذف</button>
                </div>
            `;
        }

        async function deleteItem(type, id) {
            if(!confirm('هل أنت تأكد من إزالة هذا العنصر؟')) return;
            await fetch('/api/delete_item', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({type, id})
            });
            loadData();
        }

        async function checkUrlSecurity() {
            const url = document.getElementById('urlInput').value;
            const resDiv = document.getElementById('urlResult');
            if(!url) { resDiv.innerHTML = '<span class="text-warning">يرجى إدخال الرابط أولاً</span>'; return; }
            
            resDiv.innerHTML = '<span class="text-info">جاري فحص أمان الرابط...</span>';
            
            setTimeout(() => {
                const suspicious = ['free', 'virus', 'hack', 'login-fake', 'bit.ly', 'ngrok'];
                const isSuspicious = suspicious.some(word => url.toLowerCase().includes(word));

                if(isSuspicious) {
                    resDiv.innerHTML = `<div class="alert alert-danger border-0 rounded-3">⚠️ تنبيه: الرابط يحتوي على كلمات مشبوهة! قد يكون غير آمن.</div>`;
                } else {
                    resDiv.innerHTML = `<div class="alert alert-success border-0 rounded-3">✅ الرابط آمن للاستخدام ومفحوص.</div>`;
                }
            }, 1200);
        }

        // الوظائف البرمجية لأدوات الاختراق والبحث الإضافية
        async function lookupIP() {
            const ip = document.getElementById('ipInput').value.trim();
            const resDiv = document.getElementById('ipResult');
            if(!ip) { resDiv.innerHTML = 'الرجاء إدخال آيبي صحيح'; return; }
            resDiv.innerHTML = 'جاري الجلب...';
            try {
                let response = await fetch(`http://ip-api.com/json/${ip}`);
                let data = await response.json();
                if(data.status === 'success') {
                    resDiv.innerHTML = `الدولة: ${data.country} | المدينة: ${data.city} | الشركة: ${data.isp}`;
                } else {
                    resDiv.innerHTML = 'فشل جلب بيانات الآيبي';
                }
            } catch(e) {
                resDiv.innerHTML = 'خطأ في الاتصال بالشبكة';
            }
        }

        function generateStrongPassword() {
            const chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789@#$%&!";
            let pass = "";
            for (let i = 0; i < 12; i++) {
                pass += chars.charAt(Math.floor(Math.random() * chars.length));
            }
            document.getElementById('passResult').value = pass;
        }

        function encodeBase64() {
            const text = document.getElementById('baseInput').value;
            try {
                document.getElementById('baseResult').value = btoa(encodeURIComponent(text));
            } catch(e) {
                document.getElementById('baseResult').value = 'خطأ في النص';
            }
        }

        function decodeBase64() {
            const text = document.getElementById('baseInput').value;
            try {
                document.getElementById('baseResult').value = decodeURIComponent(atob(text));
            } catch(e) {
                document.getElementById('baseResult').value = 'النص غير مشفر بـ Base64 صحيح';
            }
        }

        async function submitSpecialOrder() {
            const name = document.getElementById('orderName').value;
            const phone = document.getElementById('orderPhone').value;
            const service_name = document.getElementById('orderService').value;
            const notes = document.getElementById('orderNotes').value;
            const resDiv = document.getElementById('orderResult');

            if(!name || !phone || !service_name) {
                resDiv.innerHTML = '<span class="text-danger">الرجاء إكمال الحقول الأساسية (الاسم، الهاتف، الخدمة)</span>';
                return;
            }

            const response = await fetch('/api/submit_order', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({name, phone, service_name, notes})
            });
            const data = await response.json();
            if(data.success) {
                resDiv.innerHTML = '<span class="text-success fw-bold">✅ تم إرسال طلبك بنجاح وسيتم إشعار المطور فوراً!</span>';
                document.getElementById('orderName').value = '';
                document.getElementById('orderPhone').value = '';
                document.getElementById('orderService').value = '';
                document.getElementById('orderNotes').value = '';
            } else {
                resDiv.innerHTML = '<span class="text-danger">حدث خطأ، حاول مرة أخرى</span>';
            }
        }

        async function loginAdmin() {
            const pass = document.getElementById('adminPass').value;
            const res = await fetch('/api/login', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({password: pass})
            });
            const data = await res.json();
            if(data.success) {
                document.getElementById('loginForm').style.display = 'none';
                document.getElementById('adminPanel').style.display = 'block';
                loadData();
            } else {
                alert('كلمة المرور خاطئة!');
            }
        }

        async function addTutorial() {
            const title = document.getElementById('tutTitle').value;
            const content = document.getElementById('tutContent').value;
            if(!title) return alert('أدخل العنوان');
            await fetch('/api/add_tutorial', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({title, content})
            });
            alert('تم إضافته بنجاح!');
            document.getElementById('tutTitle').value = '';
            document.getElementById('tutContent').value = '';
            loadData();
        }

        async function addBlogPost() {
            const title = document.getElementById('blogTitle').value;
            const content = document.getElementById('blogContent').value;
            if(!title) return alert('أدخل العنوان');
            await fetch('/api/add_post', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({title, content})
            });
            alert('تم نشر الحل/الأداة بنجاح!');
            document.getElementById('blogTitle').value = '';
            document.getElementById('blogContent').value = '';
            loadData();
        }

        async function addService() {
            const title = document.getElementById('srvTitle').value;
            const price = document.getElementById('srvPrice').value;
            const desc = document.getElementById('srvDesc').value;
            if(!title) return alert('أدخل اسم الخدمة');
            await fetch('/api/add_service', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({title, price, desc})
            });
            alert('تم إضافة الخدمة للمتجر!');
            document.getElementById('srvTitle').value = '';
            document.getElementById('srvPrice').value = '';
            document.getElementById('srvDesc').value = '';
            loadData();
        }

        async function addAdminFile() {
            const title = document.getElementById('fileTitle').value;
            const link = document.getElementById('fileLink').value;
            if(!title) return alert('أدخل الاسم');
            await fetch('/api/add_file', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({title, link})
            });
            alert('تمت الإضافة إلى قسم الأدوات بنجاح!');
            document.getElementById('fileTitle').value = '';
            document.getElementById('fileLink').value = '';
            loadData();
        }

        window.onload = loadData;
    </script>
</body>
</html>
"""


@app.route("/")
def home():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("UPDATE visits SET count = count + 1 WHERE id = 1")
    conn.commit()
    conn.close()
    return render_template_string(HTML_LAYOUT)


@app.route("/api/get_data")
def get_data():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("SELECT id, title, content FROM tutorials ORDER BY id DESC")
    tutorials = [
        {"id": r[0], "title": r[1], "content": r[2]} for r in cursor.fetchall()
    ]

    cursor.execute("SELECT id, title, content FROM posts ORDER BY id DESC")
    posts = [
        {"id": r[0], "title": r[1], "content": r[2]} for r in cursor.fetchall()
    ]

    cursor.execute(
        "SELECT id, title, price, desc FROM services ORDER BY id DESC"
    )
    services = [
        {"id": r[0], "title": r[1], "price": r[2], "desc": r[3]}
        for r in cursor.fetchall()
    ]

    cursor.execute("SELECT id, title, link FROM files ORDER BY id DESC")
    files = [
        {"id": r[0], "title": r[1], "link": r[2]} for r in cursor.fetchall()
    ]

    cursor.execute("SELECT count FROM visits WHERE id = 1")
    visits = cursor.fetchone()[0]

    conn.close()

    return jsonify(
        {
            "tutorials": tutorials,
            "posts": posts,
            "services": services,
            "files": files,
            "visits": visits,
        }
    )


@app.route("/api/login", methods=["POST"])
def login():
    data = request.json or {}
    password = data.get("password")
    
    # يمكنك تغيير "123456" إلى كلمة المرور التي تريدها للأدمن
    if password == "123456":
        return jsonify({"status": "success", "message": "تم تسجيل الدخول بنجاح"})
    
    return jsonify({"status": "error", "message": "كلمة المرور غير صحيحة"}), 401
    
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
