# راهنمای اجرای نسخه کددار

نیازمند Python 3.10 یا جدیدتر است.

1. در PowerShell وارد پوشه پروژه شوید.
2. محیط مجازی بسازید: py -m venv .venv
3. فعال‌سازی: .\.venv\Scripts\Activate.ps1
4. نصب وابستگی: python -m pip install -r requirements.txt
5. اجرای آزمون‌ها: python -m pytest -q

هسته برنامه در src/reservation_app.py است. نمونه استفاده:

    from src.reservation_app import ReservationApp
    app = ReservationApp("reservations.db")
    equipment = app.add_equipment("Microscope")
    user = app.add_user("Student 1")
    app.create_reservation(equipment,user,"2026-12-10","10:00","11:00")

پایگاه داده در اولین اجرا ساخته می‌شود. prototype/index.html نمونه اولیه رابط است و هنوز به پایگاه داده متصل نیست.
