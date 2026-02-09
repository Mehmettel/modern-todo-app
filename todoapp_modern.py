import streamlit as st
import sqlite3
from datetime import datetime, timedelta
import time

# Sayfa yapılandırması
st.set_page_config(
    page_title="Modern Todo App",
    page_icon="✅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Streamlit tema - koyu ve tutarlı
if "theme" not in st.session_state:
    st.session_state.theme = "dark"

# Tutarlı renk paleti - Koyu tema
PRIMARY = "#6366f1"      # İndigo
BG_DARK = "#0f172a"      # Slate 900
BG_CARD = "#1e293b"      # Slate 800
BG_SIDEBAR = "#0f172a"
TEXT = "#f8fafc"
TEXT_MUTED = "#94a3b8"
ACCENT = "#38bdf8"       # Sky

# Modern CSS - Tutarlı koyu tema
st.markdown(f"""
<style>
    /* Ana arka plan */
    .stApp, .main {{
        background: {BG_DARK};
    }}
    
    /* Glassmorphism Kart */
    .glass-card {{
        background: {BG_CARD};
        border-radius: 16px;
        border: 1px solid rgba(99, 102, 241, 0.2);
        padding: 20px;
        margin: 10px 0;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
    }}
    
    /* Görev Kartı - Tema ile uyumlu */
    .task-card {{
        background: {BG_CARD};
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
        border-left: 4px solid {PRIMARY};
        border: 1px solid rgba(99, 102, 241, 0.2);
        transition: all 0.3s ease;
    }}
    
    .task-card:hover {{
        border-left-color: {ACCENT};
        box-shadow: 0 4px 20px rgba(99, 102, 241, 0.2);
    }}
    
    .task-card-high {{ border-left-color: #f87171; }}
    .task-card-medium {{ border-left-color: #fbbf24; }}
    .task-card-low {{ border-left-color: #4ade80; }}
    
    .task-card h3, .task-card p {{ color: {TEXT}; }}
    
    /* Zamanlayıcı */
    .timer-display {{
        font-size: 72px;
        font-weight: bold;
        text-align: center;
        color: {ACCENT};
        font-family: 'Courier New', monospace;
    }}
    
    /* Su Şişesi - Gerçek şişe şekli */
    .water-bottle-container {{
        width: 80px;
        margin: 20px auto;
        position: relative;
    }}
    
    .water-bottle {{
        width: 60px;
        height: 180px;
        margin: 0 auto;
        position: relative;
        background: linear-gradient(to bottom, 
            rgba(56, 189, 248, 0.3) 0%,
            rgba(56, 189, 248, 0.3) var(--fill, 0%),
            transparent var(--fill, 0%),
            transparent 100%);
        border: 3px solid {TEXT_MUTED};
        border-radius: 8px 8px 20px 20px;
        clip-path: polygon(
            0% 15%, 15% 0%, 85% 0%, 100% 15%,
            100% 95%, 85% 100%, 15% 100%, 0% 95%
        );
    }}
    
    .water-bottle::before {{
        content: '';
        position: absolute;
        top: -25px;
        left: 50%;
        transform: translateX(-50%);
        width: 25px;
        height: 30px;
        background: {TEXT_MUTED};
        border-radius: 4px 4px 0 0;
        border: 2px solid {TEXT_MUTED};
    }}
    
    .water-fill {{
        position: absolute;
        bottom: 0;
        left: 4px;
        right: 4px;
        height: var(--fill-height, 0%);
        background: linear-gradient(to top, #0ea5e9, #38bdf8);
        border-radius: 0 0 12px 12px;
        transition: height 0.5s ease;
    }}
    
    /* Su takibi - butonlar (son 4 kolon) */
    [data-testid="stSidebar"] [data-testid="column"]:nth-last-child(-n+4) button {{
        border-radius: 12px !important;
        min-width: 60px !important;
        min-height: 44px !important;
        padding: 8px 12px !important;
    }}
    
    /* Başlıklar */
    h1, h2, h3 {{ color: {TEXT}; }}
    
    /* Kalan görev kartı */
    .remaining-task {{
        background: {BG_CARD};
        border-radius: 10px;
        padding: 12px;
        margin: 8px 0;
        border-left: 3px solid {PRIMARY};
        color: {TEXT};
    }}
    
    /* Streamlit bileşenlerini tema ile uyumlu yap */
    .stSelectbox label, .stMultiSelect label, .stTextInput label {{
        color: {TEXT} !important;
    }}
    [data-testid="stMetricValue"] {{
        color: {ACCENT} !important;
    }}
    [data-testid="stMetricLabel"] {{
        color: {TEXT_MUTED} !important;
    }}
    .stMarkdown p, .stMarkdown span {{
        color: {TEXT};
    }}
</style>
""", unsafe_allow_html=True)

# Tarih formatlama fonksiyonu
def format_date(date_str):
    if date_str:
        try:
            date_obj = datetime.strptime(str(date_str), '%Y-%m-%d')
            return date_obj.strftime('%d/%m/%Y')
        except:
            return date_str
    return "Tarih yok"

# Veritabanı başlatma
@st.cache_resource
def init_db():
    conn = sqlite3.connect('todos_modern.db', check_same_thread=False)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS todos
        (id INTEGER PRIMARY KEY AUTOINCREMENT,
         title TEXT NOT NULL,
         description TEXT,
         due_date DATE,
         priority TEXT,
         status TEXT DEFAULT 'Bekliyor',
         category TEXT,
         created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS water_intake
        (id INTEGER PRIMARY KEY AUTOINCREMENT,
         amount INTEGER,
         date DATE DEFAULT CURRENT_DATE,
         time TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
    ''')
    conn.commit()
    return conn

conn = init_db()

# Session state başlatma
if 'current_task' not in st.session_state:
    st.session_state.current_task = None
if 'timer_running' not in st.session_state:
    st.session_state.timer_running = False
if 'timer_start' not in st.session_state:
    st.session_state.timer_start = None
if 'timer_duration' not in st.session_state:
    st.session_state.timer_duration = 25 * 60
if 'pomodoro_minutes' not in st.session_state:
    st.session_state.pomodoro_minutes = 25
if 'break_minutes' not in st.session_state:
    st.session_state.break_minutes = 5
if 'break_running' not in st.session_state:
    st.session_state.break_running = False
if 'break_duration' not in st.session_state:
    st.session_state.break_duration = 5 * 60
if 'break_start' not in st.session_state:
    st.session_state.break_start = None
if 'editing_task' not in st.session_state:
    st.session_state.editing_task = None
# Su miktarını her seferinde veritabanından oku (senkron tutmak için)
c = conn.cursor()
c.execute("SELECT COALESCE(SUM(amount), 0) FROM water_intake WHERE date = date('now')")
st.session_state.water_today = max(0, c.fetchone()[0])

# Zamanlayıcı fonksiyonları
def start_timer():
    st.session_state.timer_running = True
    st.session_state.timer_start = time.time()

def stop_timer():
    st.session_state.timer_running = False
    if st.session_state.timer_start:
        elapsed = int(time.time() - st.session_state.timer_start)
        st.session_state.timer_duration = max(0, st.session_state.timer_duration - elapsed)
    st.session_state.timer_start = None

def reset_timer():
    st.session_state.timer_running = False
    st.session_state.timer_start = None
    st.session_state.timer_duration = st.session_state.pomodoro_minutes * 60

def get_remaining_time():
    if st.session_state.timer_running and st.session_state.timer_start:
        elapsed = int(time.time() - st.session_state.timer_start)
        remaining = max(0, st.session_state.timer_duration - elapsed)
        if remaining == 0:
            stop_timer()
            st.balloons()
            st.success("🎉 Pomodoro tamamlandı! Mola zamanı.")
            st.session_state.break_duration = st.session_state.break_minutes * 60
        return remaining
    return st.session_state.timer_duration

def start_break():
    st.session_state.break_running = True
    st.session_state.break_start = time.time()

def stop_break():
    st.session_state.break_running = False
    st.session_state.break_start = None

def get_break_remaining():
    if st.session_state.break_running and st.session_state.break_start:
        elapsed = int(time.time() - st.session_state.break_start)
        remaining = max(0, st.session_state.break_duration - elapsed)
        if remaining == 0:
            stop_break()
            st.success("☕ Mola bitti! Devam edebilirsin.")
        return remaining
    return st.session_state.break_duration

def format_time(seconds):
    minutes = seconds // 60
    seconds = seconds % 60
    return f"{int(minutes):02d}:{int(seconds):02d}"

# Sidebar - Görev Ekleme ve Su Takibi
with st.sidebar:
    st.title("📝 Yeni Görev")
    
    with st.form("todo_form", clear_on_submit=True):
        title = st.text_input("Başlık", placeholder="Görev başlığı...")
        description = st.text_area("Açıklama", placeholder="Detaylar...")
        
        col1, col2 = st.columns(2)
        with col1:
            due_date = st.date_input("Bitiş Tarihi", min_value=datetime.today())
            category = st.selectbox("Kategori", ["İş", "Kişisel", "Alışveriş", "Sağlık", "Diğer"])
        with col2:
            priority = st.selectbox("Öncelik", ["Yüksek", "Orta", "Düşük"])
        
        submit = st.form_submit_button("➕ Ekle", use_container_width=True)
        
        if submit and title:
            c = conn.cursor()
            c.execute("""
                INSERT INTO todos (title, description, due_date, priority, category)
                VALUES (?, ?, ?, ?, ?)
            """, (title, description, due_date, priority, category))
            conn.commit()
            st.success("✅ Eklendi!")
            time.sleep(0.5)
            st.rerun()
    
    # Su Takibi
    st.markdown("---")
    st.title("💧 Su Takibi")
    
    daily_goal = 2000
    water_today = st.session_state.water_today
    water_percentage = min(100, (water_today / daily_goal) * 100) if daily_goal > 0 else 0
    
    # Su şişesi - SVG ile gerçek şişe şekli
    fill_height = (water_percentage / 100) * 120  # 120px gövde yüksekliği
    fill_y = 175 - fill_height  # Alttan dolar
    st.markdown(f"""
    <div style="text-align: center; padding: 10px 0;">
        <svg width="80" height="200" viewBox="0 0 80 200" style="margin: 0 auto;">
            <defs>
                <linearGradient id="waterGrad" x1="0" y1="1" x2="0" y2="0">
                    <stop offset="0" stop-color="#0ea5e9"/>
                    <stop offset="1" stop-color="#38bdf8"/>
                </linearGradient>
            </defs>
            <!-- Su doluluk (alttan yukarı) -->
            <rect x="22" y="{fill_y}" width="36" height="{max(0, fill_height)}" 
                  fill="url(#waterGrad)" opacity="0.85" rx="4"/>
            <!-- Şişe çerçevesi -->
            <path d="M20 55 L20 175 Q20 190 40 190 Q60 190 60 175 L60 55 Q60 42 40 35 Q20 42 20 55" 
                  fill="none" stroke="#64748b" stroke-width="2.5"/>
            <!-- Boyun -->
            <rect x="32" y="15" width="16" height="22" fill="none" stroke="#64748b" stroke-width="2" rx="2"/>
            <!-- Kapak -->
            <rect x="30" y="5" width="20" height="12" fill="#64748b" rx="3"/>
        </svg>
        <p style="color: {TEXT}; font-size: 18px; font-weight: bold; margin: 10px 0;">
            {water_today}ml / {daily_goal}ml
        </p>
        <p style="color: {TEXT_MUTED}; font-size: 14px;">
            %{int(water_percentage)} tamamlandı
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Özel ml girişi ve yuvarlak butonlar
    custom_ml = st.number_input("Özel miktar (ml)", min_value=50, max_value=500, value=100, step=50, key="water_custom")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button(f"-{custom_ml}", key="water_minus", help=f"-{custom_ml}ml"):
            if water_today >= custom_ml:
                c.execute("INSERT INTO water_intake (amount) VALUES (?)", (-custom_ml,))
                conn.commit()
                st.rerun()
    with col2:
        if st.button(f"+{custom_ml}", key="water_plus", help=f"+{custom_ml}ml"):
            c.execute("INSERT INTO water_intake (amount) VALUES (?)", (custom_ml,))
            conn.commit()
            st.rerun()
    with col3:
        if st.button("+250", key="water_plus_250", help="+250ml"):
            c.execute("INSERT INTO water_intake (amount) VALUES (250)")
            conn.commit()
            st.rerun()
    with col4:
        if st.button("↻", key="water_reset", help="Sıfırla"):
            c.execute("DELETE FROM water_intake WHERE date = date('now')")
            conn.commit()
            st.rerun()
    
    # İstatistikler
    st.markdown("---")
    st.title("📊 İstatistikler")
    
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM todos WHERE status = 'Bekliyor'")
    active = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM todos WHERE status = 'Tamamlandı'")
    completed = c.fetchone()[0]
    
    col1, col2 = st.columns(2)
    col1.metric("Bekleyen", active, delta=None)
    col2.metric("Tamamlanan", completed, delta=f"+{completed}")

# Ana Sayfa
if st.session_state.current_task is None:
    st.title("✅ Modern Todo Uygulaması")
    
    # Hızlı Özet
    col1, col2, col3 = st.columns(3)
    
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM todos WHERE status = 'Bekliyor' AND date(due_date) = date('now')")
    today = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM todos WHERE status = 'Bekliyor' AND date(due_date) = date('now', '+1 day')")
    tomorrow = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM todos WHERE status = 'Bekliyor' AND date(due_date) BETWEEN date('now') AND date('now', '+7 day')")
    week = c.fetchone()[0]
    
    with col1:
        st.markdown(f"""
        <div class="glass-card">
            <h3 style="text-align: center;">📅 Bugün</h3>
            <p style="text-align: center; font-size: 36px; color: {ACCENT};">{today}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="glass-card">
            <h3 style="text-align: center;">🌅 Yarın</h3>
            <p style="text-align: center; font-size: 36px; color: {ACCENT};">{tomorrow}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="glass-card">
            <h3 style="text-align: center;">📆 Bu Hafta</h3>
            <p style="text-align: center; font-size: 36px; color: {ACCENT};">{week}</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Filtreler
    st.markdown("## 🔍 Görevler")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        status_filter = st.selectbox("Durum", ["Tümü", "Bekleyen", "Tamamlanan"])
    with col2:
        priority_filter = st.selectbox("Öncelik", ["Tümü", "Yüksek", "Orta", "Düşük"])
    with col3:
        category_filter = st.selectbox("Kategori", ["Tümü", "İş", "Kişisel", "Alışveriş", "Sağlık", "Diğer"])
    
    # Görevleri getir
    query = "SELECT * FROM todos WHERE 1=1"
    if status_filter == "Bekleyen":
        query += " AND status = 'Bekliyor'"
    elif status_filter == "Tamamlanan":
        query += " AND status = 'Tamamlandı'"
    if priority_filter != "Tümü":
        query += f" AND priority = '{priority_filter}'"
    if category_filter != "Tümü":
        query += f" AND category = '{category_filter}'"
    
    query += " ORDER BY created_at DESC"
    
    c.execute(query)
    todos = c.fetchall()
    
    # Görev düzenleme formu
    if st.session_state.editing_task:
        c.execute("SELECT * FROM todos WHERE id = ?", (st.session_state.editing_task,))
        edit_todo = c.fetchone()
        if edit_todo:
            with st.form("edit_form"):
                st.markdown("### ✏️ Görevi Düzenle")
                edit_title = st.text_input("Başlık", value=edit_todo[1], key="edit_title")
                edit_desc = st.text_area("Açıklama", value=edit_todo[2] or "", key="edit_desc")
                edit_date_val = datetime.strptime(str(edit_todo[3]), '%Y-%m-%d').date() if edit_todo[3] else datetime.today()
                edit_date = st.date_input("Bitiş Tarihi", value=edit_date_val, key="edit_date")
                edit_priority = st.selectbox("Öncelik", ["Yüksek", "Orta", "Düşük"], index=["Yüksek", "Orta", "Düşük"].index(edit_todo[4]), key="edit_priority")
                cat_options = ["İş", "Kişisel", "Alışveriş", "Sağlık", "Diğer"]
                edit_category = st.selectbox("Kategori", cat_options, index=cat_options.index(edit_todo[6]) if edit_todo[6] in cat_options else 0, key="edit_category")
                col1, col2 = st.columns(2)
                with col1:
                    if st.form_submit_button("💾 Kaydet"):
                        c.execute("""
                            UPDATE todos SET title=?, description=?, due_date=?, priority=?, category=?
                            WHERE id=?
                        """, (edit_title, edit_desc, edit_date, edit_priority, edit_category, st.session_state.editing_task))
                        conn.commit()
                        st.session_state.editing_task = None
                        st.success("Görev güncellendi!")
                        st.rerun()
                with col2:
                    if st.form_submit_button("❌ İptal"):
                        st.session_state.editing_task = None
                        st.rerun()
    
    # Görevleri listele
    for todo in todos:
        priority_class = "high" if todo[4] == "Yüksek" else "medium" if todo[4] == "Orta" else "low"
        
        col1, col2, col3, col4 = st.columns([5, 1, 1, 1])
        
        with col1:
            st.markdown(f"""
            <div class="task-card task-card-{priority_class}">
                <h3>{todo[1]}</h3>
                <p>{todo[2] if todo[2] else ''}</p>
                <p style="color: {TEXT_MUTED};">
                    📂 {todo[6]} | 📅 {format_date(todo[3])} | 🎯 {todo[4]}
                </p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            if st.button("✏️", key=f"edit_{todo[0]}", help="Düzenle"):
                st.session_state.editing_task = todo[0]
                st.rerun()
        
        with col3:
            if st.button("⏱️", key=f"timer_{todo[0]}", help="Zamanlayıcı"):
                st.session_state.current_task = todo[0]
                st.rerun()
        
        with col4:
            if todo[5] == "Bekliyor":
                if st.button("✅", key=f"done_{todo[0]}", help="Tamamla"):
                    c.execute("UPDATE todos SET status = 'Tamamlandı' WHERE id = ?", (todo[0],))
                    conn.commit()
                    st.rerun()
            else:
                if st.button("🗑️", key=f"del_{todo[0]}", help="Sil"):
                    c.execute("DELETE FROM todos WHERE id = ?", (todo[0],))
                    conn.commit()
                    st.rerun()

else:
    # Görev Detay ve Zamanlayıcı Sayfası
    c = conn.cursor()
    c.execute("SELECT * FROM todos WHERE id = ?", (st.session_state.current_task,))
    task = c.fetchone()
    
    if task:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.title(f"🎯 {task[1]}")
            if task[2]:
                st.markdown(f"**Açıklama:** {task[2]}")
            st.markdown(f"**📂 Kategori:** {task[6]}")
            st.markdown(f"**📅 Bitiş:** {format_date(task[3])}")
            st.markdown(f"**🎯 Öncelik:** {task[4]}")
            
            if st.button("👈 Geri Dön"):
                st.session_state.current_task = None
                st.rerun()
            
            # Kalan görevler - boş alanı doldur
            st.markdown("---")
            st.markdown("### 📋 Kalan Görevler")
            c.execute("""
                SELECT id, title, priority, category FROM todos 
                WHERE status = 'Bekliyor' AND id != ?
                ORDER BY CASE priority WHEN 'Yüksek' THEN 1 WHEN 'Orta' THEN 2 ELSE 3 END
                LIMIT 8
            """, (st.session_state.current_task,))
            remaining = c.fetchall()
            if remaining:
                for r in remaining:
                    st.markdown(f"""
                    <div class="remaining-task">
                        <strong>{r[1]}</strong><br>
                        <small>{r[3]} | {r[2]}</small>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("Başka bekleyen görev yok.")
        
        with col2:
            st.markdown("## ⏱️ Pomodoro")
            
            # Pomodoro ayarları
            with st.expander("⚙️ Süre Ayarla"):
                options = [15, 25, 45, 90]
                current = st.session_state.pomodoro_minutes
                idx = options.index(current) if current in options else 1
                new_mins = st.selectbox("Pomodoro süresi (dakika)", options=options, index=idx, key="pomodoro_select")
                if new_mins != st.session_state.pomodoro_minutes:
                    st.session_state.pomodoro_minutes = new_mins
                    if not st.session_state.timer_running:
                        st.session_state.timer_duration = new_mins * 60
                    st.rerun()
                
                break_options = [3, 5, 10, 15]
                break_idx = break_options.index(st.session_state.break_minutes) if st.session_state.break_minutes in break_options else 1
                new_break = st.selectbox("Mola süresi (dakika)", options=break_options, index=break_idx, key="break_select")
                if new_break != st.session_state.break_minutes:
                    st.session_state.break_minutes = new_break
                    if not st.session_state.break_running:
                        st.session_state.break_duration = new_break * 60
                    st.rerun()
            
            # Mola modu veya Pomodoro modu
            if st.session_state.break_running:
                st.markdown("### ☕ Mola")
                break_remaining = get_break_remaining()
                st.markdown(f'<div class="timer-display" style="color: #4ade80;">{format_time(break_remaining)}</div>', unsafe_allow_html=True)
                if st.button("⏭️ Molayı Atla", use_container_width=True):
                    stop_break()
                    st.rerun()
                if st.session_state.break_running:
                    time.sleep(1)
                    st.rerun()
            else:
                # Pomodoro tamamlandıysa mola başlat butonu
                remaining = get_remaining_time()
                if remaining == 0 and st.session_state.timer_duration == 0:
                    st.info("Pomodoro tamamlandı!")
                    if st.button("☕ Mola Başlat", use_container_width=True):
                        start_break()
                        st.session_state.timer_duration = st.session_state.pomodoro_minutes * 60
                        st.rerun()
                else:
                    st.markdown(f'<div class="timer-display">{format_time(remaining)}</div>', unsafe_allow_html=True)
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if not st.session_state.timer_running:
                            if st.button("▶️ Başlat", use_container_width=True):
                                start_timer()
                                st.rerun()
                        else:
                            if st.button("⏸️ Durdur", use_container_width=True):
                                stop_timer()
                                st.rerun()
                    
                    with col2:
                        if st.button("🔄 Sıfırla", use_container_width=True):
                            reset_timer()
                            st.rerun()
                    
                    with col3:
                        if st.button("✅ Bitir", use_container_width=True):
                            c.execute("UPDATE todos SET status = 'Tamamlandı' WHERE id = ?", (task[0],))
                            conn.commit()
                            st.session_state.current_task = None
                            reset_timer()
                            st.success("🎉 Görev tamamlandı!")
                            time.sleep(1)
                            st.rerun()
                    
                    if st.session_state.timer_running:
                        time.sleep(1)
                        st.rerun()

