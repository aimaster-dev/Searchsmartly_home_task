# 📍 SearchSmartly – PoI Importer & Dashboard

A Django-based service for importing **Points of Interest (PoIs)** from heterogeneous sources (**CSV, JSON, XML**) and providing a professional **admin panel** and **analytics dashboard** for browsing and managing them.

---

## 🚀 Features
- **Management Command** – Import one or multiple files via CLI:  
  - CSV: `poi_id, poi_name, poi_latitude, poi_longitude, poi_category, poi_ratings`  
  - JSON: `id, name, coordinates[lat, lon], category, ratings, description`  
  - XML: `pid, pname, platitude, plongitude, pcategory, pratings`
- **Normalized Data Model** – Unified schema stored in local DB (SQLite by default).
- **Django Admin Integration** –  
  - View PoI internal ID, name, external ID, category, and average rating.  
  - Search by internal/external ID.  
  - Filter by category.  
- **Professional Dashboard** –  
  - Overview cards (total PoIs).  
  - Charts: category breakdown & rating distribution.  
  - Interactive table with search & filters.  
- **Extensible** – Ready for REST APIs (Django REST Framework included).  

---

## 🛠️ Tech Stack
- **Backend:** Django 5.x, Python 3.10+  
- **Database:** SQLite (default), can swap for Postgres/MySQL  
- **Frontend:** TailwindCSS + Chart.js (Django template based)  
- **APIs:** Django REST Framework (optional)  

---

## 📂 Project Structure
```
V SEARCHSMARTLY_POI
├─ .venv/                # Python virtual environment
├─ .vscode/              # Editor settings
├─ pois/                 # Main Django app
│  ├─ management/        # Custom management commands (import_pois)
│  ├─ migrations/        # Database migrations
│  ├─ admin.py           # Django Admin configuration
│  ├─ apps.py            # App config
│  ├─ models.py          # PoI model
│  ├─ tests.py           # Unit tests
│  └─ templates/pois/    # Dashboard templates
├─ searchsmartly/        # Django project settings
│  ├─ asgi.py
│  ├─ settings.py
│  ├─ urls.py
│  └─ wsgi.py
├─ db.sqlite3            # Local SQLite DB
├─ manage.py             # Django entrypoint
├─ README.md             # Documentation (this file)
├─ requirements.txt      # Python dependencies
└─ pyvenv.cfg            # Virtualenv config
```

---

## ⚡ Getting Started

### 1. Setup Environment
```bash
git clone <your-repo-url>
cd SEARCHSMARTLY_POI
python -m venv .venv
source .venv/bin/activate   # (on Windows: .venv\Scripts\activate)
pip install -r requirements.txt
```

### 2. Run Migrations & Create Superuser
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 3. Import Data
```bash
# Single file
python manage.py import_pois data/pois.csv

# Multiple files
python manage.py import_pois data/pois.csv data/pois.json data/pois.xml
```

### 4. Start Server
```bash
python manage.py runserver
```

---

## 🌐 Usage
- **Admin Panel:** [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)  
- **Dashboard:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)  

---

## 📊 Dashboard Overview
- **Total PoIs** card.  
- **Category distribution** (donut chart).  
- **Average rating distribution** (bar chart).  
- **Searchable table** with filters (internal ID, external ID, category).  

---

## 🔍 Requirements Coverage
✔ Django project (Python 3.10+)  
✔ Management command for CSV/JSON/XML import  
✔ PoI model in DB  
✔ Admin with list display, search & filter  
✔ Professional dashboard (charts + table)  

---

## 🧩 Assumptions
- `external_id` is unique across sources.  
- Ratings can be arrays, strings, or comma-separated → normalized to float list.  
- `avg_rating` auto-calculated on save.  
- For real-world use, categories & locations may be normalized or GIS-enabled.  

---

## 🚧 Future Improvements
- Unit tests for parsers & dashboard endpoints.  
- Add map visualization (Leaflet/Mapbox).  
- Streaming import for large files.  
- CI/CD pipeline (linting, formatting, tests).  

---

## 📜 License
MIT – free to use, modify, and extend.  
