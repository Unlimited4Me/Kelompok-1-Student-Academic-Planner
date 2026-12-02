"""GUI acceptance checks using real Tk widgets/callbacks and a disposable SQLite DB.
Run from project root: python tests/test_gui.py
Requires a graphical display. Message boxes are simulated to exercise Yes/No.
"""
import sys
import sqlite3
import tempfile
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import db_manager as db
import main


def walk(root):
    for child in root.winfo_children():
        yield child
        yield from walk(child)


def widgets(root, cls):
    return [w for w in walk(root) if type(w).__name__ == cls]


def by_text(root, text, cls=('CTkButton', 'Button')):
    if isinstance(cls, str): cls = (cls,)
    matches = [w for w in walk(root) if type(w).__name__ in cls and w.cget('text') == text]
    assert matches, f'Missing {text!r} in {root}'
    return matches[0]


def label(root, text):
    return by_text(root, text, ('CTkLabel', 'Label'))


def entry(root, placeholder, value):
    matches = [w for w in widgets(root, 'CTkEntry') if w.cget('placeholder_text') == placeholder]
    assert matches, f'Missing entry {placeholder}'
    w = matches[0]
    w.delete(0, 'end'); w.insert(0, value)
    return w


def popup(app, title):
    matches = [w for w in walk(app) if type(w).__name__ in ('CTkToplevel', 'Toplevel') and w.title().startswith(title)]
    assert matches, f'Missing popup {title}'
    return matches[-1]


def check(name):
    print(f'PASS | {name}', flush=True)


def run():
    warnings, errors, callback_errors = [], [], []
    decisions = {'yes': False}
    original = db.DB_PATH
    with tempfile.TemporaryDirectory() as folder:
        db.DB_PATH = Path(folder) / 'gui-test.db'
        app = None
        try:
            with patch('tkinter.messagebox.showwarning', side_effect=lambda *a, **k: warnings.append(a)), \
                 patch('tkinter.messagebox.showerror', side_effect=lambda *a, **k: errors.append(a)), \
                 patch('tkinter.messagebox.askyesno', side_effect=lambda *a, **k: decisions['yes']):
                db.init_db()
                db.save_setting("language", "Bahasa Indonesia")
                app = main.create_app()
                app.report_callback_exception = lambda *e: callback_errors.append(e)
                app.update()
                assert db.DB_PATH.exists() and not db.get_courses()
                check('GUI-01 startup and fresh database')
                assert main.nav_buttons['Dashboard'].cget('text').endswith('Dashboard')
                assert main.nav_buttons['Course Management'].cget('text').endswith('Course Management')
                assert isinstance(main.ctk.CTkLabel, type) and isinstance(main.ctk.CTkButton, type) and isinstance(main.ctk.CTkEntry, type)
                check('English-only UI ignores legacy language setting; native widget classes retained')
                assert 'Settings' not in main.PAGE_FUNCTIONS and 'Task Log' not in main.PAGE_FUNCTIONS
                check('FR-03 Settings excluded')
                assert set(main.NAV_ICONS) == set(main.nav_buttons)
                assert len(main.nav_buttons) == 6 and len(main.PAGE_FUNCTIONS) == 8
                assert 'Attendance Log' not in main.nav_buttons and 'Weekly Attendance' not in main.nav_buttons
                assert 'Attendance Log' in main.PAGE_FUNCTIONS and 'Weekly Attendance' in main.PAGE_FUNCTIONS
                check('Sidebar icons match six main menus; attendance subpages retained')
                today = date.today(); monday = today - timedelta(days=today.weekday())
                previous = monday - timedelta(days=7)
                db.save_setting('semester_start', (previous - timedelta(days=7)).isoformat())
                db.save_setting('semester_end', (monday + timedelta(days=28)).isoformat())
                main.show_page('Course Management'); app.update()
                def click(root, text):
                    by_text(root, text).invoke(); app.update()
                    assert not errors, errors
                    assert not callback_errors, callback_errors
                def form(name, code, start, end, priority='Medium', day='Monday'):
                    click(main.content, '+ Add Course'); w = popup(app, 'Add New Course')
                    for key, val in [('Enter course name',name),('Enter course code',code),('e.g. 3','3'),('Enter lecturer name','Demo'),('Start HH:MM',start),('End HH:MM',end),('Room *','R1')]: entry(w,key,val)
                    opts=widgets(w,'CTkOptionMenu'); opts[0].set(priority); opts[1].set(day)
                    return w
                w=form('Course A','A','19:00','20:00','High')
                entry(w,'e.g. 3','0'); click(w,'Save Course'); assert warnings and not db.get_courses(); warnings.clear()
                entry(w,'e.g. 3','²'); click(w,'Save Course'); assert warnings and not db.get_courses(); warnings.clear()
                check('ACA-04 non-convertible digit rejected without callback exception')
                entry(w,'e.g. 3','3'); entry(w,'Room *',''); click(w,'Save Course'); assert warnings and not db.get_courses(); warnings.clear()
                entry(w,'Room *','R1'); click(w,'Save Course'); a=db.get_courses()[0]['course_id']
                check('CM-04 credits/room validation and Add Course')
                w=form('Course B','B','20:00','21:00','Low'); click(w,'Save Course'); assert warnings and len(db.get_courses())==1; warnings.clear()
                entry(w,'Start HH:MM','20:01'); click(w,'Save Course'); b=next(c['course_id'] for c in db.get_courses() if c['course_code']=='B')
                check('BUG-02 Add Course touching rejected; one-minute gap accepted')
                w=form('Duplicate','A','10:00','11:00'); click(w,'Save Course'); assert warnings and len(db.get_courses())==2; warnings.clear(); click(w,'Cancel')
                check('CM duplicate code and cancel Add Course')
                def detail(cid):
                    card=next(w for w in walk(main.content) if getattr(w,'_course_card_id',None)==cid)
                    card._course_detail_button.invoke(); app.update(); return popup(app,'Course Detail')
                w=detail(b); click(w,'Modify Course'); w=popup(app,'Modify Course'); entry(w,'Start HH:MM','20:00'); click(w,'Save Changes'); assert warnings; warnings.clear()
                entry(w,'Start HH:MM','20:02'); click(w,'Save Changes'); w=popup(app,'Course Detail'); assert db.get_course_schedules(b)[0]['start_time']=='20:02'; w.destroy(); app.update()
                check('BUG-02 Modify Course rejects touching and returns to Overview')
                w=detail(a); click(w,'Modify Course'); w=popup(app,'Modify Course'); click(w,'+ Add Another Schedule');
                opts=widgets(w,'CTkOptionMenu'); opts[-1].set('Tuesday')
                for key,val in [('Start HH:MM','18:00'),('End HH:MM','19:00'),('Room *','R2')]:
                    matches=[x for x in widgets(w,'CTkEntry') if x.cget('placeholder_text')==key]; matches[-1].delete(0,'end'); matches[-1].insert(0,val)
                click(w,'Save Changes'); w=popup(app,'Course Detail'); assert len(db.get_course_schedules(a))==2; w.destroy(); main.show_page('Course Management'); app.update()
                cards=[x for x in walk(main.content) if hasattr(x,'_course_card_id')]; assert [x._course_card_id for x in cards]==[a,b] and cards[0].grid_info()['column']==0 and cards[1].grid_info()['column']==1
                assert len(cards)==len(db.get_courses())
                check('CM-01/02/03 course grid, priority order and multiple schedules')
                w=detail(a); tabs=widgets(w,'CTkTabview')[0]; tabs.set('Course Agenda'); app.update(); label(w,'0 task remain'); click(w,'Add Task'); t=popup(app,'Add Task')
                for key,val in [('Enter task name','Task A'),('YYYY-MM-DD',(today+timedelta(days=1)).isoformat()),('HH:MM','20:00')]: entry(t,key,val)
                entry(t,'HH:MM','9:5'); click(t,'Save Task'); assert warnings and not db.get_course_tasks(a); warnings.clear()
                entry(t,'HH:MM','20:00'); click(t,'Save Task'); task=db.get_course_tasks(a)[0]; tid=task['task_id']; label(w,'1 task remain')
                menu=widgets(w,'CTkOptionMenu')[0]
                with patch.object(db,'update_task_status',side_effect=sqlite3.OperationalError('simulated failure')):
                    menu._dropdown_callback('Completed'); app.update()
                    assert len(errors)==1 and not callback_errors and menu.get()=='Not Started'
                    assert db.get_task(tid)['status']=='Not Started'; errors.clear()
                decisions['yes']=True
                with patch.object(db,'delete_task',side_effect=sqlite3.OperationalError('simulated failure')):
                    by_text(w,'Delete').invoke(); app.update()
                    assert len(errors)==1 and not callback_errors and db.get_task(tid); errors.clear()
                check('ACA-07 task status and deletion failures handled')
                menu._dropdown_callback('Completed'); app.update(); assert db.get_task(tid)['status']=='Completed'; label(w,'0 task remain')
                menu=widgets(w,'CTkOptionMenu')[0]; assert menu.get()=='Completed'; menu._dropdown_callback('Not Started'); app.update(); assert db.get_task(tid)['status']=='Not Started'; label(w,'1 task remain')
                check('FR-01 reversible Completed status and task count')
                click(w,'Edit'); t=popup(app,'Edit Task'); assert not widgets(t,'CTkOptionMenu'); entry(t,'Enter task name','Edited A'); click(t,'Save Changes'); assert db.get_task(tid)['course_id']==a and db.get_task(tid)['title']=='Edited A'
                check('FR-02 Edit Task stays in originating course')
                decisions['yes']=False; click(w,'Delete'); assert db.get_task(tid); decisions['yes']=True; click(w,'Delete'); assert db.get_task(tid) is None; label(w,'0 task remain')
                check('Task delete No/Yes')
                tabs.set('Course Attendance'); app.update(); label(w,'Attendance Summary'); assert not any(x.cget('text')=='Attendance Summary' for x in widgets(tabs.tab('Overview'),'CTkLabel'))
                check('CM-05 Attendance summary in Attendance tab')
                w.destroy(); app.update()
                db.save_task('Active A',a,(today+timedelta(days=1)).isoformat(),'20:00'); t2=db.save_task('Completed A',a,(today+timedelta(days=1)).isoformat(),'20:00'); db.update_task_status(t2,'Completed'); tb=db.save_task('Task B',b,(today+timedelta(days=1)).isoformat(),'21:00')
                # Actual weekly attendance confirmation on a past class.
                main.attendance_dependencies['weekly_target_date']=previous
                main.show_page('Weekly Attendance'); app.update(); unverified=by_text(main.content,'UNVERIFIED  ›','Button'); unverified.invoke(); app.update(); dlg=popup(app,'Confirm Attendance'); click(dlg,'Present')
                assert any(x['status']=='Present' for x in db.get_attendance())
                click(main.content,'Next Week ›'); click(main.content,'‹ Previous Week'); click(main.content,'Go To Today')
                check('ATT-01 weekly attendance confirmation and week navigation')
                # Check all populated pages and read-only manager.
                ev=db.save_event('Demo Event','Personal',today.isoformat(),(today+timedelta(days=2)).isoformat(),'08:00','09:00','Room')
                for name in main.PAGE_FUNCTIONS:
                    main.show_page(name); app.update(); assert main.content.winfo_children(); assert not callback_errors,callback_errors
                    check('NAV | '+name)
                main.show_page('Event and Task Manager'); app.update(); assert not any(x.cget('text') in ('Add Task','Edit','Delete') for x in widgets(main.content,'CTkButton'))
                check('Task manager read-only')
                main.show_page('Event Management'); app.update(); click(main.content,'Modify'); t=popup(app,'Modify Event'); entry(t,'Enter event name','Edited Event')
                # Open a calendar widget then select its initial date; no date change needed.
                date_btn=by_text(t,main.fmt_date(today.isoformat())); date_btn.invoke(); app.update(); cal=next(x for x in walk(app) if type(x).__name__ in ('CTkToplevel','Toplevel') and any(type(y).__name__=='Calendar' for y in walk(x))); click(cal,'Select Date')
                with patch.object(db,'update_event',side_effect=sqlite3.OperationalError('simulated failure')):
                    by_text(t,'Save Events').invoke(); app.update()
                    assert len(errors)==1 and not callback_errors and db.get_event(ev)['title']=='Demo Event'; errors.clear()
                click(t,'Save Events'); assert db.get_event(ev)['title']=='Edited Event'
                check('EV-01 event modify and calendar picker')
                decisions['yes']=True
                with patch.object(db,'delete_event',side_effect=sqlite3.OperationalError('simulated failure')):
                    by_text(main.content,'Delete').invoke(); app.update()
                    assert len(errors)==1 and not callback_errors and db.get_event(ev); errors.clear()
                decisions['yes']=False; click(main.content,'Delete'); assert db.get_event(ev); decisions['yes']=True; click(main.content,'Delete'); assert not db.get_event(ev)
                check('EV-02 event delete No/Yes')
                # Add event through real canvas event and time picker.
                canvas=next(x for x in walk(main.content) if getattr(x,'_event_filter_label',None)=='+ Add Event'); canvas.event_generate('<Button-1>',x=10,y=10); app.update(); t=popup(app,'Create New Event'); entry(t,'Enter event name','New Event'); entry(t,'Enter event location','R1')
                times=[x for x in widgets(t,'CTkButton') if x.cget('text')=='00:00']; times[-1].invoke(); app.update(); picker=popup(app,'Choose Time'); click(picker,'01'); click(picker,'Select')
                with patch.object(db,'save_event',side_effect=sqlite3.OperationalError('simulated failure')):
                    by_text(t,'Save Events').invoke(); app.update()
                    assert len(errors)==1 and not callback_errors and not any(x['title']=='New Event' for x in db.get_events()); errors.clear()
                click(t,'Save Events'); assert any(x['title']=='New Event' for x in db.get_events())
                check('ACA-06 event add, modify and delete failures handled')
                check('EV-03 Add Event and time picker')
                main.show_page('Course Management'); app.update(); w=detail(a); decisions['yes']=False; click(w,'Delete Course'); assert db.get_course(a); decisions['yes']=True; click(w,'Delete Course'); assert not db.get_course(a) and not db.get_course_tasks(a) and not db.get_course_schedules(a) and not db.get_attendance(a); assert db.get_course(b) and db.get_task(tb) and db.get_events()
                check('BUG-01 GUI Delete Course No/Yes and related data cleanup')
                assert not errors and not callback_errors, (errors,callback_errors)
                check('GUI acceptance callback checks complete')
        finally:
            if app is not None: app.destroy()
            db.DB_PATH=original

if __name__=='__main__': run()
