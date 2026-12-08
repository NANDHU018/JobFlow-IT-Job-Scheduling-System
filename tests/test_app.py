import tempfile, os, unittest
from app import create_app

class AppTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.db=os.path.join(self.tmp.name,'test.sqlite3')
  self.app=create_app({'TESTING':True,'DATABASE':self.db,'SECRET_KEY':'test-secret'}); self.client=self.app.test_client()
 def tearDown(self): self.tmp.cleanup()
 def register(self,email='a@example.com',password='password1',confirm='password1'):
  return self.client.post('/api/auth/register',json={'full_name':'Test User','email':email,'password':password,'confirm_password':confirm})
 def login(self,email='a@example.com',password='password1'): return self.client.post('/api/auth/login',json={'email':email,'password':password})
 def auth(self): self.register(); self.login()
 def job(self,**kwargs):
  d={'title':'Test job','team':'Backend','priority':'High','start_date':'2026-10-12','end_date':'2026-10-20','progress':0};d.update(kwargs);return self.client.post('/api/jobs',json=d)
 def test_auth_and_protected_routes(self):
  self.assertEqual(self.client.get('/api/jobs').status_code,401);self.assertEqual(self.register().status_code,201);self.assertEqual(self.login(password='wrongpass1').status_code,401);self.assertEqual(self.login().status_code,200);self.assertEqual(self.client.get('/api/jobs').status_code,200);self.client.post('/api/auth/logout',json={});self.assertEqual(self.client.get('/api/jobs').status_code,401)
 def test_registration_validation_and_hash(self):
  self.assertEqual(self.register(password='weak',confirm='weak').status_code,400);self.assertEqual(self.register(confirm='different1').status_code,400);self.assertEqual(self.register().status_code,201);self.assertEqual(self.register().status_code,409)
  import sqlite3
  with sqlite3.connect(self.db) as c: pw=c.execute('select password_hash from users').fetchone()[0]
  self.assertNotEqual(pw,'password1')
 def test_job_crud_and_persistence(self):
  self.auth();r=self.job();self.assertEqual(r.status_code,201);jid=r.json['job']['id'];self.assertEqual(self.client.get('/api/jobs/'+jid).status_code,200);self.assertEqual(self.client.patch('/api/jobs/'+jid,json={'title':'Changed','team':'Backend','priority':'High','start_date':'2026-10-12','end_date':'2026-10-20','progress':0}).status_code,200)
  app2=create_app({'TESTING':True,'DATABASE':self.db,'SECRET_KEY':'test-secret'});c2=app2.test_client()
  with c2.session_transaction() as s: s['user_id']=1;s['full_name']='Test User'
  self.assertEqual(len(c2.get('/api/jobs').json['jobs']),1);self.assertEqual(c2.delete('/api/jobs/'+jid).status_code,200)
 def test_transitions_and_dependencies(self):
  self.auth();a=self.job(title='Prerequisite').json['job']['id'];b=self.job(title='Dependent',dependencies=[a]).json['job']['id'];self.assertEqual(self.client.post('/api/jobs/'+b+'/start').status_code,409);self.assertEqual(self.client.post('/api/jobs/'+a+'/start').status_code,200);self.assertEqual(self.client.post('/api/jobs/'+a+'/complete').status_code,200);self.assertEqual(self.client.post('/api/jobs/'+b+'/start').status_code,200)
 def test_validation_and_greedy_scheduler(self):
  self.auth();self.assertEqual(self.job(start_date='2026-10-21',end_date='2026-10-20').status_code,400)
  self.job(title='Later deadline',priority='High',end_date='2026-11-20')
  self.job(title='Earlier deadline',priority='High',end_date='2026-11-05')
  rec=self.client.get('/api/scheduler/recommendation')
  self.assertEqual(rec.status_code,200);self.assertEqual(rec.json['next_job']['title'],'Earlier deadline')
  self.assertEqual(self.client.post('/api/scheduler/start-next',json={}).status_code,200)

if __name__=='__main__': unittest.main()
