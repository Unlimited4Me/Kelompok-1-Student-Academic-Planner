"""Run with Python 3; no external dependencies. Uses a temporary database."""
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / 'src'))
import db_manager as db

class RegressionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.original_path = db.DB_PATH
        self.addCleanup(setattr, db, 'DB_PATH', self.original_path)
        db.DB_PATH = Path(self.tmp.name) / 'test.db'
        db.init_db()
        self.a = db.save_course('Course A','A',3,'Demo','High',[('Monday','19:00','20:00','R1')])
        self.b = db.save_course('Course B','B',2,'Demo','Low',[('Tuesday','20:00','21:00','R2')])
    def test_boundaries(self):
        for start,end in [('19:30','20:30'),('20:00','21:00'),('18:00','19:00'),('19:00','20:00'),('18:00','21:00')]:
            with self.subTest(start=start,end=end): self.assertTrue(db.course_schedule_conflicts('Monday',start,end))
        for start,end in [('20:01','21:00'),('17:00','18:59')]:
            with self.subTest(start=start,end=end): self.assertFalse(db.course_schedule_conflicts('Monday',start,end))
        self.assertFalse(db.course_schedule_conflicts('Tuesday','19:00','20:00',self.b))
        self.assertFalse(db.course_schedule_conflicts('Wednesday','19:00','20:00'))
        self.assertFalse(db.course_schedule_conflicts('Monday','19:00','20:00',self.a))
        self.assertTrue(db.course_schedule_conflicts('Monday','20:00','21:00',self.b))
    def test_delete_course(self):
        t1=db.save_task('Task A',self.a,'2026-12-01','20:00')
        t2=db.save_task('Completed A',self.a,'2026-12-02','20:00')
        db.update_task_status(t2,'Completed')
        t3=db.save_task('Task B',self.b,'2026-12-01','20:00')
        db.save_attendance(self.a,'2026-11-23','Present')
        db.save_attendance(self.b,'2026-11-24','Absent')
        db.save_event('Event','Personal','2026-12-01','2026-12-01')
        db.delete_course(self.a)
        with db.get_connection() as conn:
            for table in ('courses','tasks','attendance','course_schedules'):
                self.assertEqual(conn.execute(f'SELECT COUNT(*) FROM {table} WHERE course_id=?',(self.a,)).fetchone()[0],0)
                self.assertGreater(conn.execute(f'SELECT COUNT(*) FROM {table} WHERE course_id=?',(self.b,)).fetchone()[0],0)
            self.assertEqual(conn.execute('SELECT COUNT(*) FROM tasks WHERE course_id IS NULL').fetchone()[0],0)
            self.assertEqual(conn.execute('SELECT COUNT(*) FROM events').fetchone()[0],1)
            self.assertEqual(conn.execute('PRAGMA foreign_key_check').fetchall(),[])
    def test_rollback(self):
        t=db.save_task('Task A',self.a,'2026-12-01','20:00')
        db.save_attendance(self.a,'2026-11-23','Present')
        with db.get_connection() as conn:
            conn.execute("CREATE TRIGGER reject_delete BEFORE DELETE ON courses BEGIN SELECT RAISE(ABORT, 'test'); END;")
        with self.assertRaises(Exception): db.delete_course(self.a)
        self.assertIsNotNone(db.get_task(t))
        self.assertIsNotNone(db.get_course(self.a))
        self.assertEqual(len(db.get_course_schedules(self.a)),1)
        self.assertIsNotNone(db.get_attendance_record(self.a,'2026-11-23'))

    def test_connection_closed(self):
        import sqlite3
        with db.get_connection() as conn:
            conn.execute('SELECT 1')
        with self.assertRaises(sqlite3.ProgrammingError):
            conn.execute('SELECT 1')
        with self.assertRaisesRegex(RuntimeError, 'test'):
            with db.get_connection() as failed:
                raise RuntimeError('test')
        with self.assertRaises(sqlite3.ProgrammingError):
            failed.execute('SELECT 1')

    def test_import_isolation(self):
        import subprocess
        code = "import db_manager as db; assert not db.DB_PATH.exists()"
        # Test in a clean source copy so any pre-existing user database is irrelevant.
        import shutil
        dest = Path(self.tmp.name) / 'isolated'
        dest.mkdir()
        shutil.copy(Path(db.__file__), dest / 'db_manager.py')
        subprocess.run([sys.executable, '-c', code], cwd=dest, check=True)
        self.assertFalse((dest / 'database').exists())

if __name__ == '__main__': unittest.main(verbosity=2)
