# Modern Todo Uygulaması

Görev takibi, Pomodoro zamanlayıcı ve su takibi özelliklerine sahip Streamlit tabanlı bir todo uygulaması.

## Özellikler

- **Görev yönetimi:** Ekleme, düzenleme, tamamlama, silme
- **Kategori ve öncelik:** İş, Kişisel, Alışveriş, Sağlık, Diğer
- **Pomodoro:** Ayarlanabilir süre (15/25/45/90 dk), mola süresi (3/5/10/15 dk)
- **Su takibi:** Günlük hedef 2000ml, özel miktar ve hızlı butonlarla takip
- **İstatistikler:** Bekleyen / tamamlanan görev sayıları
- **Koyu tema:** Tutarlı modern arayüz

## Gereksinimler

- Python 3.8+
- Streamlit

## Kurulum

```bash
git clone https://github.com/KULLANICI_ADI/REPO_ADI.git
cd REPO_ADI
pip install -r requirements.txt
```

## Çalıştırma

```bash
streamlit run todoapp_modern.py
```

veya

```bash
python -m streamlit run todoapp_modern.py
```

Tarayıcıda varsayılan adres: `http://localhost:8501`

## Proje yapısı

```
.
├── todoapp_modern.py    # Ana uygulama
├── .streamlit/
│   └── config.toml     # Tema ayarları
├── requirements.txt
└── README.md
```

Veritabanı (`todos_modern.db`) ilk çalıştırmada otomatik oluşturulur.

## Lisans

MIT
