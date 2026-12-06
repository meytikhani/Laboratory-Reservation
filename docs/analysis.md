# تحلیل سامانه

## نمودار فعالیت ثبت رزرو و کنترل تداخل
~~~plantuml
@startuml
start
:انتخاب تجهیز و کاربر;
:ورود تاریخ و ساعت شروع/پایان;
if (ورودی معتبر است؟) then (بله)
 if (تجهیز فعال است؟) then (بله)
  :جست‌وجوی رزرو فعال هم‌پوشان همان تجهیز;
  if (تداخل وجود دارد؟) then (بله)
   :نمایش پیام رد رزرو;
   stop
  else (خیر)
   :ثبت رزرو;
   :نمایش پیام موفقیت;
   stop
  endif
 else (خیر)
  :پیام تجهیز غیرفعال است;
  stop
 endif
else (خیر)
 :نمایش خطای ورودی;
 stop
endif
@enduml
~~~

## نمودار فعالیت لغو رزرو
~~~plantuml
@startuml
start
:انتخاب رزرو;
if (رزرو وجود دارد و فعال است؟) then (بله)
 :تأیید لغو;
 :تغییر وضعیت به لغوشده;
 :نمایش نتیجه;
else (خیر)
 :پیام نامعتبر/قبلاً لغوشده;
endif
stop
@enduml
~~~

## مدل مفهومی دامنه
~~~plantuml
@startuml
class Equipment {
 equipment_id
 name
 availability_status
}
class User {
 user_id
 display_name
}
class Reservation {
 reservation_id
 reservation_date
 start_time
 end_time
 status
}
Equipment "1" -- "0..*" Reservation : برای
User "1" -- "0..*" Reservation : ثبت‌کننده
@enduml
~~~

هر رزرو دقیقاً به یک تجهیز و یک کاربر متصل است. هر تجهیز و کاربر می‌تواند صفر تا چند رزرو داشته باشد. وضعیت رزرو active یا cancelled است. بازه‌ها نیمه‌بازند؛ رزروهای ۱۰–۱۱ و ۱۱–۱۲ مجاورند و تداخل ندارند.
