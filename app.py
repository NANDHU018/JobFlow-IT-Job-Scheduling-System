import os, re, sqlite3, secrets
from datetime import date, datetime, timezone
from functools import wraps
from pathlib import Path
from flask import Flask, jsonify, request, render_template, redirect, session, url_for, g
from werkzeug.security import generate_password_hash, check_password_hash
from dsa.structures import JobLinkedList, LinkedQueue, LinkedPriorityQueue, LinkedStack, DependencyGraph, JobSearchTree, linear_search, merge_sort, binary_search, greedy_schedule

BASE=Path(__file__).resolve().parent

def create_app(test_config=None):
    app=Flask(__name__)
    app.config.update(SECRET_KEY=os.environ.get('SECRET_KEY') or secrets.token_hex(32), DATABASE=str(BASE/'instance'/'jobflow.sqlite3'), SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_SECURE=os.environ.get('SESSION_COOKIE_SECURE','0')=='1', PERMANENT_SESSION_LIFETIME=3600)
    if test_config: app.config.update(test_config)
    Path(app.config['DATABASE']).parent.mkdir(parents=True,exist_ok=True)
    def connect():
        c=sqlite3.connect(app.config['DATABASE']); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c
    def init_db():
        with connect() as c:
            c.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT NOT NULL, email TEXT NOT NULL COLLATE NOCASE UNIQUE, password_hash TEXT NOT NULL, created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,title TEXT NOT NULL,description TEXT NOT NULL DEFAULT '',team TEXT NOT NULL,priority TEXT NOT NULL,status TEXT NOT NULL,start_date TEXT NOT NULL,end_date TEXT NOT NULL,progress INTEGER NOT NULL DEFAULT 0,created_by INTEGER NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL,FOREIGN KEY(created_by) REFERENCES users(id));
            CREATE TABLE IF NOT EXISTS dependencies(job_id TEXT NOT NULL, depends_on TEXT NOT NULL, PRIMARY KEY(job_id,depends_on),FOREIGN KEY(job_id) REFERENCES jobs(id) ON DELETE CASCADE,FOREIGN KEY(depends_on) REFERENCES jobs(id) ON DELETE CASCADE);
            CREATE TABLE IF NOT EXISTS activity(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL,job_id TEXT,action TEXT NOT NULL,details TEXT NOT NULL,created_at TEXT NOT NULL,FOREIGN KEY(user_id) REFERENCES users(id));''')
    init_db()
    def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
    def error(message,status=400): return jsonify({'error':message}),status
    def auth_required(fn):
        @wraps(fn)
        def wrapped(*a,**kw):
            if not session.get('user_id'):
                if request.path.startswith('/api/'): return error('Authentication required. Please log in.',401)
                return redirect(url_for('login_page'))
            return fn(*a,**kw)
        return wrapped
    @app.before_request
    def csrf_check():
        # SameSite cookie plus origin check for mutating browser requests.
        if request.method in ('POST','PUT','PATCH','DELETE') and session.get('user_id') and request.path.startswith('/api/'):
            origin=request.headers.get('Origin')
            if origin and origin.rstrip('/') != request.host_url.rstrip('/'): return error('Request origin could not be verified.',403)
    @app.get('/')
    def index(): return redirect(url_for('dashboard_page') if session.get('user_id') else url_for('login_page'))
    @app.get('/login')
    def login_page(): return redirect(url_for('dashboard_page')) if session.get('user_id') else render_template('login.html')
    @app.get('/register')
    def register_page(): return redirect(url_for('dashboard_page')) if session.get('user_id') else render_template('register.html')
    @app.get('/dashboard')
    @auth_required
    def dashboard_page(): return render_template('dashboard.html', user_name=session.get('full_name','User'))
    @app.get('/health')
    def health(): return jsonify({'status':'ok'})
    @app.post('/api/auth/register')
    def register():
        data=request.get_json(silent=True) or {}; name=str(data.get('full_name','')).strip(); email=str(data.get('email','')).strip().lower(); pw=str(data.get('password','')); confirm=str(data.get('confirm_password',''))
        if not name or len(name)>100: return error('Enter your full name (maximum 100 characters).')
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or len(email)>254: return error('Enter a valid email address.')
        if len(pw)<8 or not re.search(r'[A-Za-z]',pw) or not re.search(r'\d',pw): return error('Password must be at least 8 characters and include at least one letter and one number.')
        if pw!=confirm: return error('Password and confirmation do not match.')
        try:
            with connect() as c: c.execute('INSERT INTO users(full_name,email,password_hash,created_at) VALUES(?,?,?,?)',(name,email,generate_password_hash(pw),now()))
        except sqlite3.IntegrityError: return error('An account with this email address already exists.',409)
        return jsonify({'message':'Account created successfully. Please log in.'}),201
    @app.post('/api/auth/login')
    def login():
        data=request.get_json(silent=True) or {}; email=str(data.get('email','')).strip().lower(); pw=str(data.get('password',''))
        if not email or not pw: return error('Enter your email address and password.')
        with connect() as c: row=c.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
        if not row or not check_password_hash(row['password_hash'],pw): return error('Invalid email address or password.',401)
        session.clear(); session['user_id']=row['id']; session['full_name']=row['full_name']; session.permanent=True
        return jsonify({'message':'Login successful.','user':{'full_name':row['full_name'],'email':row['email']}})
    @app.post('/api/auth/logout')
    def logout(): session.clear(); return jsonify({'message':'Logged out successfully.'})
    @app.get('/api/auth/me')
    @auth_required
    def me():
        with connect() as c: row=c.execute('SELECT full_name,email FROM users WHERE id=?',(session['user_id'],)).fetchone()
        return jsonify(dict(row))
    def fetch_jobs(c):
        rows=c.execute('SELECT * FROM jobs ORDER BY created_at DESC').fetchall(); jobs=[]
        for r in rows:
            j=dict(r); j['dependencies']=[x['depends_on'] for x in c.execute('SELECT depends_on FROM dependencies WHERE job_id=?',(j['id'],))]; jobs.append(j)
        return jobs
    def log(c,job_id,action,details): c.execute('INSERT INTO activity(user_id,job_id,action,details,created_at) VALUES(?,?,?,?,?)',(session['user_id'],job_id,action,details,now()))
    def rebuild(c):
        jobs=fetch_jobs(c); registry=JobLinkedList(); queue=LinkedQueue(); pq=LinkedPriorityQueue(); stack=LinkedStack(); graph=DependencyGraph()
        tree=JobSearchTree()
        for j in jobs: registry.insert(j); tree.insert(j['id'],j); graph.add_job(j['id'])
        for j in jobs: graph.set_dependencies(j['id'],j['dependencies'])
        for j in sorted(jobs,key=lambda item:item['created_at']):
            if j['status']=='Scheduled': queue.enqueue(j); pq.enqueue(j)
        for r in c.execute('SELECT * FROM (SELECT * FROM activity ORDER BY id DESC LIMIT 100) ORDER BY id ASC'): stack.push(dict(r))
        return registry,queue,pq,stack,graph,jobs,tree
    def validate_job(data, existing=None):
        title=str(data.get('title','')).strip(); team=str(data.get('team','')).strip(); priority=data.get('priority','Medium'); status=(existing or {}).get('status','Scheduled')
        start=str(data.get('start_date','')).strip(); end=str(data.get('end_date','')).strip(); desc=str(data.get('description','')).strip(); progress=data.get('progress',0)
        if not title or len(title)>150: raise ValueError('Job title is required (maximum 150 characters).')
        if not team or len(team)>100: raise ValueError('Assigned team is required (maximum 100 characters).')
        if priority not in ('High','Medium','Low'): raise ValueError('Priority must be High, Medium, or Low.')
        try: sd=date.fromisoformat(start); ed=date.fromisoformat(end)
        except ValueError: raise ValueError('Enter valid start and end dates.')
        if ed<sd: raise ValueError('End date cannot be earlier than start date.')
        if isinstance(progress,bool) or not str(progress).isdigit() or not 0<=int(progress)<=100: raise ValueError('Progress must be a whole number from 0 to 100.')
        progress=int(progress)
        if status=='Completed': progress=100
        elif progress==100: status='Completed'
        return {'title':title,'description':desc,'team':team,'priority':priority,'start_date':start,'end_date':end,'progress':progress,'status':status}
    @app.get('/api/jobs')
    @auth_required
    def list_jobs():
        with connect() as c: jobs=rebuild(c)[0].traverse()
        q=request.args.get('q','').strip(); status=request.args.get('status',''); team=request.args.get('team',''); priority=request.args.get('priority',''); sort=request.args.get('sort','created_at')
        if q:
            exact=binary_search(sorted(jobs,key=lambda x:x['id']),q,key=lambda x:x['id'])
            matches=linear_search(jobs,q)
            jobs=([exact] if exact else []) + [j for j in matches if not exact or j['id']!=exact['id']]
        if status: jobs=[j for j in jobs if j['status']==status]
        if team: jobs=[j for j in jobs if j['team']==team]
        if priority: jobs=[j for j in jobs if j['priority']==priority]
        keys={'start_date':lambda x:x['start_date'],'end_date':lambda x:x['end_date'],'priority':lambda x:LinkedPriorityQueue.RANK[x['priority']],'progress':lambda x:x['progress'],'title':lambda x:x['title'].casefold(),'created_at':lambda x:x['created_at']}
        if sort in keys: jobs=merge_sort(jobs,keys[sort])
        return jsonify({'jobs':jobs})
    @app.post('/api/jobs')
    @auth_required
    def create_job():
        data=request.get_json(silent=True) or {}
        try: j=validate_job(data)
        except ValueError as e: return error(str(e))
        with connect() as c:
            dependencies=data.get('dependencies',[])
            if not isinstance(dependencies,list) or any(not isinstance(dep,str) for dep in dependencies): return error('Dependencies must be a list of job IDs.')
            for dep in dependencies:
                if not c.execute('SELECT 1 FROM jobs WHERE id=?',(dep,)).fetchone(): return error(f'Dependency {dep} does not exist.',400)
            last=c.execute("SELECT id FROM jobs WHERE id GLOB 'JOB-[0-9]*' ORDER BY CAST(SUBSTR(id,5) AS INTEGER) DESC LIMIT 1").fetchone(); n=(int(last['id'][4:])+1 if last else 1); jid=f'JOB-{n:03d}'
            ts=now(); c.execute('INSERT INTO jobs(id,title,description,team,priority,status,start_date,end_date,progress,created_by,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(jid,j['title'],j['description'],j['team'],j['priority'],j['status'],j['start_date'],j['end_date'],j['progress'],session['user_id'],ts,ts))
            for dep in dependencies: c.execute('INSERT INTO dependencies(job_id,depends_on) VALUES(?,?)',(jid,dep))
            try: rebuild(c)[4].topological_order()
            except ValueError: return error('Dependencies contain a circular reference.',400)
            log(c,jid,'Job created',f"Created {j['title']}")
            result=dict(c.execute('SELECT * FROM jobs WHERE id=?',(jid,)).fetchone())
        return jsonify({'job':result,'message':'Job created.'}),201
    @app.get('/api/jobs/<jid>')
    @auth_required
    def get_job(jid):
        with connect() as c:
            jobs=fetch_jobs(c); j=rebuild(c)[6].search(jid)
            if not j: return error('Job not found.',404)
            j['history']=[dict(x) for x in c.execute('SELECT action,details,created_at FROM activity WHERE job_id=? ORDER BY id DESC',(jid,))]
        return jsonify({'job':j})
    @app.route('/api/jobs/<jid>',methods=['PUT','PATCH'])
    @auth_required
    def update_job(jid):
        data=request.get_json(silent=True) or {}
        with connect() as c:
            old=c.execute('SELECT * FROM jobs WHERE id=?',(jid,)).fetchone()
            if not old: return error('Job not found.',404)
            try: j=validate_job(data,dict(old))
            except ValueError as e: return error(str(e))
            ts=now(); c.execute('UPDATE jobs SET title=?,description=?,team=?,priority=?,start_date=?,end_date=?,progress=?,status=?,updated_at=? WHERE id=?',(j['title'],j['description'],j['team'],j['priority'],j['start_date'],j['end_date'],j['progress'],j['status'],ts,jid)); log(c,jid,'Job updated',f"Updated {j['title']}")
            if 'dependencies' in data:
                dependencies=data['dependencies']
                if not isinstance(dependencies,list) or any(not isinstance(dep,str) for dep in dependencies):
                    c.rollback(); return error('Dependencies must be a list of job IDs.')
                if len(dependencies)!=len(set(dependencies)):
                    c.rollback(); return error('Duplicate prerequisites are not allowed.')
                for dep in dependencies:
                    if dep==jid or not c.execute('SELECT 1 FROM jobs WHERE id=?',(dep,)).fetchone():
                        c.rollback(); return error('Dependencies must reference existing, different jobs.')
                c.execute('DELETE FROM dependencies WHERE job_id=?',(jid,))
                for dep in dependencies: c.execute('INSERT INTO dependencies VALUES(?,?)',(jid,dep))
                try: rebuild(c)[4].topological_order()
                except ValueError: c.rollback(); return error('Circular dependency detected.')
        return jsonify({'message':'Job updated.'})
    @app.delete('/api/jobs/<jid>')
    @auth_required
    def delete_job(jid):
        with connect() as c:
            if not c.execute('SELECT 1 FROM jobs WHERE id=?',(jid,)).fetchone(): return error('Job not found.',404)
            log(c,jid,'Job deleted',f'Deleted {jid}'); rebuild(c)[0].delete(jid); c.execute('DELETE FROM jobs WHERE id=?',(jid,))
            c.execute('DELETE FROM dependencies WHERE depends_on=?',(jid,))
        return jsonify({'message':'Job deleted.'})
    def transition(jid, action):
        with connect() as c:
            row=c.execute('SELECT * FROM jobs WHERE id=?',(jid,)).fetchone()
            if not row: return error('Job not found.',404)
            j=dict(row); deps=[x['depends_on'] for x in c.execute('SELECT depends_on FROM dependencies WHERE job_id=?',(jid,))]
            completed={x['id'] for x in c.execute("SELECT id FROM jobs WHERE status='Completed'")}
            if action=='start':
                if j['status']!='Scheduled': return error('Only scheduled jobs can be started.',409)
                if any(d not in completed for d in deps): return error('Complete all prerequisite jobs before starting this job.',409)
                status='Running'; progress=max(j['progress'],1); msg='Job started.'
            elif action=='complete':
                if j['status']!='Running': return error('Only running jobs can be completed.',409)
                status='Completed'; progress=100; msg='Job completed.'
            elif action=='cancel':
                if j['status'] in ('Completed','Cancelled'): return error('Completed or cancelled jobs cannot be cancelled.',409)
                status='Cancelled'; progress=j['progress']; msg='Job cancelled.'
            elif action=='progress':
                p=(request.get_json(silent=True) or {}).get('progress')
                if j['status']!='Running': return error('Progress can only be changed for running jobs.',409)
                if isinstance(p,bool) or not isinstance(p,int) or not 0<=p<=100: return error('Progress must be a whole number from 0 to 100.')
                progress=p; status='Completed' if p==100 else 'Running'; msg='Progress updated.'
            c.execute('UPDATE jobs SET status=?,progress=?,updated_at=? WHERE id=?',(status,progress,now(),jid)); log(c,jid,{'start':'Job started','complete':'Job completed','cancel':'Job cancelled','progress':'Progress updated'}[action],f'{status}: {progress}%')
        return jsonify({'message':msg,'status':status,'progress':progress})
    @app.post('/api/jobs/<jid>/start')
    @auth_required
    def start_job(jid): return transition(jid,'start')
    @app.post('/api/jobs/<jid>/complete')
    @auth_required
    def complete_job(jid): return transition(jid,'complete')
    @app.post('/api/jobs/<jid>/cancel')
    @auth_required
    def cancel_job(jid): return transition(jid,'cancel')
    @app.patch('/api/jobs/<jid>/progress')
    @auth_required
    def progress_job(jid): return transition(jid,'progress')
    @app.post('/api/scheduler/start-next')
    @auth_required
    def start_next():
        with connect() as c:
            jobs=fetch_jobs(c); graph=rebuild(c)[4]; completed={j['id'] for j in jobs if j['status']=='Completed'}
            eligible=greedy_schedule(jobs,completed,graph)
            if not eligible: return error('No eligible scheduled jobs are waiting. Complete prerequisite jobs or create a scheduled job.',409)
            chosen=eligible[0]
        return transition(chosen['id'],'start')
    @app.get('/api/scheduler/recommendation')
    @auth_required
    def scheduler_recommendation():
        with connect() as c:
            jobs=fetch_jobs(c); graph=rebuild(c)[4]
        completed={j['id'] for j in jobs if j['status']=='Completed'}
        ordered=greedy_schedule(jobs,completed,graph)
        return jsonify({'next_job':ordered[0] if ordered else None,'eligible_jobs':ordered,'rule':'Highest priority first; ties use earliest deadline, then earliest start date.'})

    @app.get('/api/stats')
    @auth_required
    def stats():
        with connect() as c: jobs=fetch_jobs(c); activity=[dict(x) for x in c.execute('SELECT * FROM activity ORDER BY id DESC LIMIT 8')]
        counts={s:sum(j['status']==s for j in jobs) for s in ('Scheduled','Running','Completed','Cancelled')}
        teams={}
        for j in jobs:
            t=teams.setdefault(j['team'],{'team':j['team'],'jobs':0,'running':0,'completed':0,'average_progress':0,'_sum':0}); t['jobs']+=1; t['running']+=j['status']=='Running'; t['completed']+=j['status']=='Completed'; t['_sum']+=j['progress']
        for t in teams.values(): t['average_progress']=round(t.pop('_sum')/t['jobs']) if t['jobs'] else 0
        today=date.today().isoformat()
        return jsonify({'total':len(jobs),'counts':counts,'average_progress':round(sum(j['progress'] for j in jobs)/len(jobs)) if jobs else 0,'overdue':[j for j in jobs if j['end_date']<today and j['status'] not in ('Completed','Cancelled')],'upcoming':sorted([j for j in jobs if j['end_date']>=today and j['status'] not in ('Completed','Cancelled')],key=lambda x:x['end_date'])[:5],'teams':list(teams.values()),'activity':activity})
    @app.get('/api/schedule')
    @auth_required
    def schedule():
        with connect() as c: return jsonify({'jobs':sorted(fetch_jobs(c),key=lambda x:(x['start_date'],x['end_date']))})
    @app.get('/api/activity')
    @auth_required
    def activity():
        with connect() as c: rows=c.execute('SELECT a.*,u.full_name FROM activity a JOIN users u ON u.id=a.user_id ORDER BY a.id DESC LIMIT 100').fetchall()
        history=LinkedStack()
        for row in reversed(rows): history.push(dict(row))
        return jsonify({'activity':history.contents()})
    @app.get('/api/dependencies/order')
    @auth_required
    def dependency_order():
        with connect() as c: graph=rebuild(c)[4]
        try:
            order=graph.topological_order()
            roots=[node for node,deps in graph.snapshot().items() if not deps]
            breadth=[]
            for root in roots: breadth.extend(x for x in graph.bfs(root) if x not in breadth)
            return jsonify({'order':order,'breadth_first':breadth})
        except ValueError as e: return error(str(e),409)
    @app.errorhandler(404)
    def not_found(e):
        if request.path.startswith('/api/'): return error('Endpoint or record not found.',404)
        return 'Page not found',404
    @app.errorhandler(500)
    def internal_error(e):
        app.logger.exception('Unhandled application error')
        if request.path.startswith('/api/'): return error('An unexpected server error occurred.',500)
        return 'An unexpected error occurred.',500
    return app

app=create_app()
if __name__=='__main__': app.run(debug=os.environ.get('FLASK_DEBUG')=='1')
