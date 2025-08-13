# zepPark

zepPark is a web-based parking management system built with Flask. It allows users to register, book parking spots, view and release their bookings, and see summaries. Admins can manage parking lots, view users, search/filter lots, and see revenue/statistics.

---

## Features

### User Features
- Register and log in securely
- Book available parking spots for a chosen time window
- View and release your bookings
- See a summary of your active and completed reservations

### Admin Features
- Direct login with preset credentials (auto-created on first login)
- Dashboard with all parking lots and their statuses
- Add, edit, and delete parking lots and their spots
- View all registered users
- Search/filter parking lots by location, price, pincode, status, or user
- View revenue and statistics (charts, totals, etc.)

---

## Tech Stack

- **Backend:** Flask, Flask-Login, Flask-WTF, Flask-SQLAlchemy
- **Frontend:** Jinja2 Templates (HTML/CSS)
- **Database:** SQLite (default, can be changed)
- **Forms & Validation:** WTForms

---

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/23f3002112/zepPark.git
   cd zepPark
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   venv\Scripts\activate   # On Windows
   # source venv/bin/activate   # On Linux/Mac
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up the database:**
   - The database will be created automatically on first run if using SQLite.
   - The admin user is auto-created on first login if not present.

---

## Usage

1. **Run the application:**
   ```bash
   flask run
   ```
   or (if you have an `app.py` or `run.py`):
   ```bash
   python app.py
   ```

2. **Access in your browser:**
   ```
   http://127.0.0.1:5000/
   ```

---

## Admin Login

- **Email:** `admin420@gmail.com`
- **Password:** `raju5944`

The admin user is auto-created on first login if not present.

---

## User Flow

1. **Register** with your email, password, address, and pincode.
2. **Login** to access your dashboard.
3. **Book a spot** by selecting a parking lot and providing time and vehicle details.
4. **View your bookings** and release a spot when done.
5. **See your reservation summary** (active/completed).

---

## Admin Flow

1. **Login** with the admin credentials above.
2. **Dashboard** shows all parking lots, available/occupied spots.
3. **Add/Edit/Delete** parking lots and manage spots.
4. **View all users** and their details.
5. **Search/filter** lots by various criteria.
6. **View revenue and statistics** for all lots.

---

## Project Structure

```
zepPark/
│
├── controllers/
│   ├── routes.py
│   ├── models.py
│   └── forms.py
├── templates/
│   ├── home.html
│   ├── login.html
│   ├── register.html
│   ├── user_dashboard.html
│   ├── my_bookings.html
│   ├── user_summary.html
│   └── admin/
│       ├── admin_dashboard.html
│       ├── addlots.html
│       ├── view_users.html
│       ├── admin_search.html
│       └── admin_summary.html
├── static/
│   └── (CSS, JS, images)
├── requirements.txt
└── README.md
```

---

## Customization

- **Change Admin Credentials:**  
  Edit `ADMIN_EMAIL` and `ADMIN_PASSWORD` in `controllers/routes.py`.

- **Switch Database:**  
  Update the database URI in your Flask app config.

- **Add More Features:**  
  You can extend the system with notifications, payment integration, or more analytics.

---

## Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

---

## License

[MIT](LICENSE)

---

## Acknowledgements

- Flask & Flask Extensions
- WTForms
- Bootstrap (if used in templates)

---

**Enjoy using zepPark!**