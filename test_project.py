import sys, tempfile, subprocess, unittest, os, io, contextlib
from pathlib import Path
import database as db
from modules.registry import ALL_MODULES
from modules.miniapps import SavingsAccount
from ui import certificate

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); old_db=db.DB_PATH; old_cert=certificate.CERT_DIR; self.addCleanup(setattr,db,'DB_PATH',old_db); self.addCleanup(setattr,certificate,'CERT_DIR',old_cert); db.DB_PATH=Path(self.tmp.name)/'test.db'; certificate.CERT_DIR=Path(self.tmp.name)/'certs'; db.initialize(); self.user=db.login('student','Student@123')
    def test_auth(self):
        db.register('example','example@test.com','123456','123456'); self.assertEqual(db.login('example@test.com','123456')['username'],'example')
        with self.assertRaises(ValueError): db.login('example','wrong')
        with self.assertRaises(ValueError): db.register('example','another@test.com','123456','123456')
        with self.assertRaises(ValueError): db.register('new','invalid','123456','123456')
        self.assertEqual(db.login('admin','Admin@123')['role'],'admin')
    def test_progress_and_certificates(self):
        uid=self.user['id']; self.assertFalse(certificate.eligible(uid,0)); self.assertFalse(certificate.eligible(uid,1))
        for m in ALL_MODULES:
            for t in m['topics']: db.mark_topic_complete(uid,m['id'],t['id'])
            db.mark_topic_complete(uid,m['id'],1)
            db.save_quiz_score(uid,m['id'],7,10); db.save_quiz_score(uid,m['id'],6,10)
            self.assertEqual(db.get_best_quiz_score(uid,m['id'])[0],7); self.assertTrue(certificate.eligible(uid,m['id']))
        self.assertEqual(db.overall(uid),100); self.assertTrue(certificate.eligible(uid,0)); path,status=certificate.issue(self.user,1); self.assertTrue(path.exists()); self.assertEqual(certificate.issue(self.user,1)[1],'already_issued'); self.assertTrue(certificate.issue(self.user,0)[0].exists()); self.assertEqual(len(db.certificates(uid)),2)
    def test_course_examples(self):
        self.assertEqual(sum(len(m['topics']) for m in ALL_MODULES),89); self.assertEqual(sum(len(m['quiz']) for m in ALL_MODULES),70)
        for m in ALL_MODULES:
            for t in m['topics']:
                with self.subTest(topic=t['title']):
                    old=os.getcwd()
                    try:
                        os.chdir(self.tmp.name)
                        with contextlib.redirect_stdout(io.StringIO()): exec(compile(t['code'],t['title'],'exec'),{})
                    finally: os.chdir(old)
    def test_bank(self):
        a=SavingsAccount('test'); a.deposit(100); self.assertEqual(a.balance,102); a.withdraw(2); self.assertEqual(a.balance,100)
        with self.assertRaises(ValueError): a.withdraw(101)
    def test_gui(self):
        if '--gui' not in getattr(sys, 'argv_original', sys.argv): self.skipTest('Desktop smoke test not requested')
        import tkinter as tk
        from ui.app import LearningHub
        from modules.miniapps import launch
        r=tk.Tk(); self.addCleanup(r.destroy); app=LearningHub(r); r.update(); app.login_screen(); app.register_screen(); app.user=self.user; app.dashboard(); app.course(); app.topic(1,1); app.quiz(1); app.progress(); app.certs(); r.update()
        for mid in range(1,8):
            w=launch(r,mid,self.user); r.update(); w.destroy()
        app.user=db.login('admin','Admin@123'); app.admin(); r.update()
if __name__=='__main__':
    sys.argv_original=sys.argv[:]; sys.argv=[x for x in sys.argv if x!='--gui']; unittest.main(verbosity=2)
