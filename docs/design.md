# طراحی سامانه

## نمودار کلاس طراحی
~~~plantuml
@startuml
class Equipment {
 +id: int
 +name: str
 +status: str
 +is_bookable(): bool
}
class User {
 +id: int
 +display_name: str
}
class Reservation {
 +id: int
 +equipment_id: int
 +user_id: int
 +reservation_date: date
 +start_time: time
 +end_time: time
 +status: str
 +cancel(): void
}
class ReservationService {
 +create_reservation(...)
 +has_conflict(...)
 +cancel_reservation(id)
 +list_by_equipment(id)
 +list_by_user(id)
 +count_by_equipment(from, to)
}
class ReservationRepository {
 +insert(reservation)
 +find_conflict(...)
 +update_status(id, status)
 +list(...)
}
ReservationService --> ReservationRepository
Equipment "1" -- "0..*" Reservation
User "1" -- "0..*" Reservation
@enduml
~~~

## نمودار توالی ثبت رزرو
~~~plantuml
@startuml
actor دانشجو
participant "رابط کاربر" as UI
participant ReservationService as Service
database SQLite as DB
دانشجو -> UI: انتخاب تجهیز و بازه
UI -> Service: create_reservation(...)
Service -> Service: اعتبارسنجی
Service -> DB: بررسی فعال بودن تجهیز
Service -> DB: جست‌وجوی رزرو هم‌پوشان
alt تداخل وجود دارد
 DB --> Service: رزرو هم‌پوشان
 Service --> UI: ConflictError
 UI --> دانشجو: پیام تداخل؛ بدون ثبت
else تداخل ندارد
 DB --> Service: تداخلی نیست
 Service -> DB: INSERT reservation
 DB --> Service: شناسه رزرو
 Service --> UI: نتیجه موفق
 UI --> دانشجو: تأیید رزرو
end
@enduml
~~~

## تصمیم‌های طراحی
Python 3 و SQLite پیشنهاد شده‌اند. منطق تداخل در سرویس و ذخیره‌سازی در مخزن داده قرار می‌گیرد. بررسی تداخل و ثبت رزرو باید در یک تراکنش انجام شود. لغو با تغییر وضعیت انجام می‌شود، نه حذف فیزیکی رکورد.
