import sqlite3
from datetime import date, time

class ReservationError(ValueError):
    pass

class ConflictError(ReservationError):
    pass

class ReservationApp:
    def __init__(self, db_path="reservations.db"):
        self.db_path = str(db_path)
        with self.connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS equipment(
              id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE,
              status TEXT NOT NULL CHECK(status IN ('active','inactive')));
            CREATE TABLE IF NOT EXISTS users(
              id INTEGER PRIMARY KEY, display_name TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS reservations(
              id INTEGER PRIMARY KEY, equipment_id INTEGER NOT NULL REFERENCES equipment(id),
              user_id INTEGER NOT NULL REFERENCES users(id), reservation_date TEXT NOT NULL,
              start_time TEXT NOT NULL, end_time TEXT NOT NULL,
              status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','cancelled')));
            """)
    def connect(self):
        db=sqlite3.connect(self.db_path)
        db.execute("PRAGMA foreign_keys=ON")
        return db
    def add_equipment(self,name,status="active"):
        if not name or status not in ("active","inactive"):
            raise ReservationError("نام یا وضعیت تجهیز نامعتبر است")
        with self.connect() as db:
            cur=db.execute("INSERT INTO equipment(name,status) VALUES(?,?)",(name,status))
            return cur.lastrowid
    def add_user(self,name):
        if not name: raise ReservationError("نام کاربر الزامی است")
        with self.connect() as db:
            return db.execute("INSERT INTO users(display_name) VALUES(?)",(name,)).lastrowid
    def list_equipment(self):
        with self.connect() as db:
            return db.execute("SELECT id,name,status FROM equipment ORDER BY name").fetchall()
    def create_reservation(self,equipment_id,user_id,day,start,end):
        try:
            d=date.fromisoformat(day).isoformat()
            s=time.fromisoformat(start).strftime("%H:%M:%S")
            e=time.fromisoformat(end).strftime("%H:%M:%S")
        except (TypeError,ValueError):
            raise ReservationError("تاریخ یا ساعت نامعتبر است")
        if s>=e: raise ReservationError("ساعت شروع باید قبل از پایان باشد")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            equipment=db.execute("SELECT status FROM equipment WHERE id=?",(equipment_id,)).fetchone()
            user=db.execute("SELECT id FROM users WHERE id=?",(user_id,)).fetchone()
            if not equipment or not user: raise ReservationError("تجهیز یا کاربر یافت نشد")
            if equipment[0]!="active": raise ReservationError("تجهیز غیرفعال است")
            conflict=db.execute("""SELECT 1 FROM reservations
              WHERE equipment_id=? AND reservation_date=? AND status='active'
              AND start_time < ? AND ? < end_time LIMIT 1""",(equipment_id,d,e,s)).fetchone()
            if conflict: raise ConflictError("این تجهیز در بازه انتخاب‌شده رزرو است")
            cur=db.execute("""INSERT INTO reservations
              (equipment_id,user_id,reservation_date,start_time,end_time)
              VALUES(?,?,?,?,?)""",(equipment_id,user_id,d,s,e))
            return cur.lastrowid
    def cancel_reservation(self,reservation_id):
        with self.connect() as db:
            cur=db.execute("UPDATE reservations SET status='cancelled' WHERE id=? AND status='active'",(reservation_id,))
            return cur.rowcount==1
    def list_by_equipment(self,equipment_id):
        with self.connect() as db:
            return db.execute("SELECT * FROM reservations WHERE equipment_id=? ORDER BY reservation_date,start_time",(equipment_id,)).fetchall()
    def list_by_user(self,user_id):
        with self.connect() as db:
            return db.execute("SELECT * FROM reservations WHERE user_id=? ORDER BY reservation_date,start_time",(user_id,)).fetchall()
    def count_by_equipment(self,from_date,to_date):
        try:
            start=date.fromisoformat(from_date); end=date.fromisoformat(to_date)
        except ValueError: raise ReservationError("بازه تاریخ نامعتبر است")
        if start>end: raise ReservationError("تاریخ شروع گزارش بعد از پایان است")
        with self.connect() as db:
            return db.execute("""SELECT e.id,e.name,COUNT(r.id) FROM equipment e
              LEFT JOIN reservations r ON r.equipment_id=e.id AND r.status='active'
              AND r.reservation_date BETWEEN ? AND ?
              GROUP BY e.id,e.name ORDER BY e.name""",(start.isoformat(),end.isoformat())).fetchall()
