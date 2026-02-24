# 🏥 MediCare – Clinic Management Web App

A full-stack web application for managing clinic appointments, built with **Flask** and **SQLite**. Supports three user roles: **Patient**, **Doctor**, and **Admin**, and works fully **offline** with all assets self-hosted.

---

## ✨ Features

- 🔐 **Authentication** — Register & login (Patient / Doctor / Admin)
- 📅 **Doctor Calendar** — Doctors set their availability by selecting time slots on an interactive calendar
- 🗓️ **Patient Booking** — Patients browse available slots and book appointments
- 💬 **Live Chat** — Real-time messaging between users
- 🛠️ **Admin Dashboard** — Manage users and appointments
- 📴 **Fully Offline** — All CSS (Tailwind), JS (FullCalendar), and fonts (Inter) are self-hosted

---

## 🛠️ Tech Stack

| Layer    | Technology                      |
|----------|---------------------------------|
| Backend  | Python 3, Flask                 |
| Database | SQLite (via Flask-SQLAlchemy)   |
| Auth     | Flask-Login                     |
| Frontend | Tailwind CSS, FullCalendar v6   |
| Font     | Inter (self-hosted)             |

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/Amine-UrMenToR/JobIn-POO.git
cd JobIn-POO/clinic_app
```

### 2. Create & activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your_secret_key_here
```

### 5. Run the app

```bash
python run.py
```

Then open your browser at: **[http://localhost:5000](http://localhost:5000)**

---

## 📁 Project Structure

```
clinic_app/
├── app/
│   ├── __init__.py          # App factory
│   ├── models.py            # Database models
│   ├── routes/              # Blueprints (auth, patient, doctor, admin, chat)
│   ├── static/
│   │   ├── css/             # Tailwind CSS + fonts CSS (offline)
│   │   ├── js/              # Tailwind JS + FullCalendar JS (offline)
│   │   └── fonts/           # Inter font files (offline)
│   └── templates/           # Jinja2 HTML templates
├── config.py                # Flask configuration
├── requirements.txt         # Python dependencies
├── run.py                   # App entry point
└── .env                     # Secret key (not committed)
```

---

## 👥 User Roles

| Role    | Capabilities                                              |
|---------|-----------------------------------------------------------|
| Patient | Register, browse doctors, book appointments, chat         |
| Doctor  | Set availability via calendar, manage bookings, chat      |
| Admin   | View all users & appointments, manage the platform        |

---

## 📄 License

This project is for educational purposes — **Jobintech 2026**.
