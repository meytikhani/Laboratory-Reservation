import pytest
from src.reservation_app import ReservationApp, ConflictError, ReservationError

@pytest.fixture
def app(tmp_path):
    a=ReservationApp(tmp_path/"test.db")
    a.equipment=a.add_equipment("Microscope")
    a.other=a.add_equipment("Centrifuge")
    a.off=a.add_equipment("Disabled","inactive")
    a.user=a.add_user("Student A")
    a.user2=a.add_user("Student B")
    return a

def book(a,equipment=None,user=None,start="10:00",end="11:00",day="2026-12-10"):
    return a.create_reservation(equipment or a.equipment,user or a.user,day,start,end)

def test_add_equipment(app):
    assert len(app.list_equipment())==3

def test_create_reservation(app):
    assert book(app)>0

def test_overlap_rejected_without_insert(app):
    book(app)
    with pytest.raises(ConflictError): book(app,start="10:30",end="11:30")
    assert len(app.list_by_equipment(app.equipment))==1

def test_adjacent_ranges_allowed(app):
    book(app)
    assert book(app,start="11:00",end="12:00")>0

def test_different_equipment_no_conflict(app):
    book(app)
    assert book(app,equipment=app.other)>0

def test_cancelled_reservation_does_not_block(app):
    rid=book(app)
    assert app.cancel_reservation(rid)
    assert book(app)>0

def test_invalid_range_rejected(app):
    with pytest.raises(ReservationError): book(app,start="11:00",end="10:00")

def test_inactive_equipment_rejected(app):
    with pytest.raises(ReservationError): book(app,equipment=app.off)

def test_list_by_user(app):
    book(app,user=app.user)
    book(app,user=app.user2,start="11:00",end="12:00")
    assert len(app.list_by_user(app.user))==1

def test_report_counts(app):
    book(app); book(app,equipment=app.other)
    report=app.count_by_equipment("2026-12-01","2026-12-31")
    counts={row[1]:row[2] for row in report}
    assert counts["Microscope"]==1
    assert counts["Centrifuge"]==1

def test_sql_like_text_is_data(app):
    uid=app.add_user("x'); DROP TABLE users;--")
    assert app.list_by_user(uid)==[]
    assert len(app.list_equipment())==3

def test_double_cancel_returns_false(app):
    rid=book(app)
    assert app.cancel_reservation(rid)
    assert not app.cancel_reservation(rid)
