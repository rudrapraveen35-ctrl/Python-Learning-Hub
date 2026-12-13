import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import subprocess, sys, tempfile, webbrowser, shutil
from pathlib import Path
from config import BG,NAV,BLUE,PASS_THRESHOLD
import database as db
from modules.registry import ALL_MODULES,get_module
from modules.miniapps import launch,TITLES
from ui.certificate import eligible,issue

class LearningHub:
    def __init__(self,root):
        self.root=root; self.user=None; root.title('Python Learning Hub'); root.geometry('1100x740'); root.minsize(820,580); root.configure(bg=BG)
        style=ttk.Style(root); style.theme_use('clam'); style.configure('TFrame',background=BG); style.configure('TLabel',background=BG,foreground=NAV,font=('Arial',11)); style.configure('TButton',font=('Arial',11),padding=7); style.configure('Accent.TButton',background=BLUE,foreground='white'); style.map('Accent.TButton',background=[('active','#1d4ed8')]); style.configure('TProgressbar',background=BLUE); style.configure('TRadiobutton',background=BG,font=('Arial',10)); self.landing()
    def clear(self):
        for child in self.root.winfo_children(): child.destroy()
    def heading(self,p,title,sub=''):
        ttk.Label(p,text=title,font=('Arial',24,'bold')).pack(anchor='w',pady=(0,5))
        if sub: ttk.Label(p,text=sub,wraplength=750).pack(anchor='w',pady=(0,15))
    def button(self,p,text,cmd,accent=False,**pack):
        b=ttk.Button(p,text=text,command=cmd,style='Accent.TButton' if accent else 'TButton'); b.pack(**(pack or {'fill':'x','pady':4})); return b
    def landing(self):
        self.user=None; self.clear(); f=ttk.Frame(self.root,padding=35); f.place(relx=.5,rely=.5,anchor='center',width=560)
        self.heading(f,'Python Learning Hub','Learn Python. Practise code. Track your progress.'); ttk.Label(f,text='7 modules  •  89 topics  •  70 quiz questions',font=('Arial',13)).pack(pady=20)
        self.button(f,'Log in',self.login_screen,True); self.button(f,'Create an account',self.register_screen)
    def auth(self,register=False):
        self.clear(); f=ttk.Frame(self.root,padding=30); f.place(relx=.5,rely=.5,anchor='center',width=460); self.heading(f,'Create account' if register else 'Welcome back','Python Learning Hub'); entries=[]
        for label in (['Username','Email','Password','Confirm password'] if register else ['Username or email','Password']):
            ttk.Label(f,text=label).pack(anchor='w'); e=ttk.Entry(f,show='*' if 'password' in label.lower() else ''); e.pack(fill='x',pady=(4,12)); entries.append(e)
        def submit():
            try:
                values=[e.get() for e in entries]
                if register:
                    db.register(*values); messagebox.showinfo('Success','Account created successfully. Please log in.'); self.login_screen()
                else:
                    self.user=db.login(*values); self.admin() if self.user['role']=='admin' else self.dashboard()
            except ValueError as e: messagebox.showerror('Error',str(e))
        self.button(f,'Register' if register else 'Log in',submit,True); self.button(f,'Back to welcome',self.landing); entries[0].focus_set(); entries[-1].bind('<Return>',lambda e:submit())
    def login_screen(self): self.auth()
    def register_screen(self): self.auth(True)
    def shell(self,title,sub=''):
        self.clear(); header=tk.Frame(self.root,bg=NAV,height=54); header.pack(fill='x'); tk.Label(header,text='Python Learning Hub',bg=NAV,fg='white',font=('Arial',17,'bold')).pack(side='left',padx=20,pady=14); tk.Label(header,text=self.user['username'],bg=NAV,fg='white').pack(side='right',padx=20)
        side=tk.Frame(self.root,bg=NAV,width=185); side.pack(side='left',fill='y'); side.pack_propagate(False)
        options=[('Admin dashboard',self.admin)] if self.user['role']=='admin' else [('Dashboard',self.dashboard),('Learning modules',self.course),('Progress',self.progress),('Certificates',self.certs)]
        for text,fn in options+[('Logout',self.landing)]: tk.Button(side,text=text,command=fn,bg=NAV,fg='white',activebackground=BLUE,activeforeground='white',relief='flat',anchor='w',padx=16,pady=10).pack(fill='x')
        body=ttk.Frame(self.root,padding=22); body.pack(side='left',fill='both',expand=True); self.heading(body,title,sub); return body
    def scroll(self,p):
        outer=ttk.Frame(p); outer.pack(fill='both',expand=True); canvas=tk.Canvas(outer,bg=BG,highlightthickness=0); bar=ttk.Scrollbar(outer,orient='vertical',command=canvas.yview); bar.pack(side='right',fill='y'); canvas.pack(side='left',fill='both',expand=True); canvas.configure(yscrollcommand=bar.set); frame=ttk.Frame(canvas); wid=canvas.create_window((0,0),window=frame,anchor='nw'); frame.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all'))); canvas.bind('<Configure>',lambda e:canvas.itemconfigure(wid,width=e.width)); return frame
    def meter(self,p,label,value):
        ttk.Label(p,text=f'{label} — {value:.1f}%').pack(anchor='w',pady=(9,3)); ttk.Progressbar(p,value=value,maximum=100).pack(fill='x',pady=(0,4))
    def dashboard(self):
        p=self.shell('Welcome back, '+self.user['username'],'Your learning overview'); uid=self.user['id']; self.meter(p,'Overall completion',db.overall(uid)); self.button(p,'Continue learning',self.course,True); f=self.scroll(p)
        for m in ALL_MODULES: self.meter(f,m['title'],db.percent(len(db.get_completed_topic_ids(uid,m['id'])),len(m['topics'])))
    def course(self):
        p=self.shell('Learning modules','Choose a module to study, practise and take its quiz.'); f=self.scroll(p)
        for m in ALL_MODULES:
            mid=m['id']; n=len(db.get_completed_topic_ids(self.user['id'],mid)); row=ttk.Frame(f,padding=6); row.pack(fill='x'); ttk.Label(row,text=f"{mid}. {m['title']} ({n}/{len(m['topics'])})",font=('Arial',12,'bold')).pack(side='left'); self.button(row,'Open',lambda mid=mid:self.topic(mid,1),True,side='right'); ttk.Separator(f).pack(fill='x')
    def topic(self,mid,tid):
        m=get_module(mid); t=m['topics'][tid-1]; p=self.shell(m['title']); top=ttk.Frame(p); top.pack(fill='x'); self.button(top,'Modules',self.course,side='left'); self.button(top,'Quiz',lambda:self.quiz(mid),side='right'); self.button(top,'Mini-app',lambda:launch(self.root,mid,self.user),side='right',padx=5)
        left=ttk.Frame(p); left.pack(side='left',fill='y',padx=(0,14),pady=12); topics=tk.Listbox(left,width=25,exportselection=False,font=('Arial',10)); topics.pack(side='left',fill='y'); sb=ttk.Scrollbar(left,command=topics.yview); sb.pack(side='right',fill='y'); topics.configure(yscrollcommand=sb.set); completed=db.get_completed_topic_ids(self.user['id'],mid)
        for x in m['topics']: topics.insert('end',('✓ ' if x['id'] in completed else '  ')+x['title'])
        topics.selection_set(tid-1); topics.see(tid-1)
        def select(e):
            s=topics.curselection()
            if s and s[0]+1!=tid: self.topic(mid,s[0]+1)
        topics.bind('<<ListboxSelect>>',select)
        right=ttk.Frame(p); right.pack(side='left',fill='both',expand=True,pady=12); self.heading(right,t['title'],t['theory']); ttk.Label(right,text='Key points',font=('Arial',12,'bold')).pack(anchor='w'); ttk.Label(right,text='• '+ '\n• '.join(t['key_points']),wraplength=520).pack(anchor='w',pady=4); ttk.Label(right,text='Python code example (editable)',font=('Arial',12,'bold')).pack(anchor='w'); code=tk.Text(right,height=7,bg='#172b48',fg='#e2e8f0',insertbackground='white',font=('Consolas',11)); code.pack(fill='both',expand=True); code.insert('1.0',t['code']); output=tk.Text(right,height=4,wrap='word'); output.pack(fill='both',expand=True,pady=4)
        actions=ttk.Frame(right); actions.pack(fill='x')
        def run():
            output.delete('1.0','end')
            try:
                with tempfile.TemporaryDirectory() as tmp:
                    proc=subprocess.run([sys.executable,'-c',code.get('1.0','end-1c')],cwd=tmp,capture_output=True,text=True,input='',timeout=4)
                output.insert('end',proc.stdout+proc.stderr or '(No output)')
            except subprocess.TimeoutExpired: output.insert('end','Execution timed out (4 seconds).')
            except Exception as e: output.insert('end',str(e))
        def complete(): db.mark_topic_complete(self.user['id'],mid,tid); self.topic(mid,tid)
        self.button(actions,'Run code',run,True,side='left'); self.button(actions,'Video tutorial',lambda:webbrowser.open(t['video']),side='left',padx=4); self.button(actions,'Completed ✓' if tid in completed else 'Mark complete',complete,side='right'); nav=ttk.Frame(right); nav.pack(fill='x',pady=4)
        if tid>1: self.button(nav,'Previous',lambda:self.topic(mid,tid-1),side='left')
        if tid<len(m['topics']): self.button(nav,'Next topic',lambda:self.topic(mid,tid+1),side='right')
    def quiz(self,mid):
        m=get_module(mid); p=self.shell(m['title']+' — Quiz','Select one answer per question. Passing score: 70%.'); self.button(p,'Back to module',lambda:self.topic(mid,1),anchor='w'); bottom=ttk.Frame(p); bottom.pack(side='bottom',fill='x'); f=self.scroll(p); variables=[]
        for i,q in enumerate(m['quiz'],1):
            ttk.Label(f,text=f"{i}. {q['question']}",font=('Arial',12,'bold'),wraplength=740).pack(anchor='w',pady=(12,5)); v=tk.IntVar(value=-1); variables.append(v)
            for j,o in enumerate(q['options']):
                # Labels are wrapped separately to fit long definitions.
                row=ttk.Frame(f); row.pack(fill='x'); ttk.Radiobutton(row,variable=v,value=j).pack(side='left'); lab=ttk.Label(row,text=o,wraplength=650); lab.pack(side='left',fill='x'); lab.bind('<Button-1>',lambda e,v=v,j=j:v.set(j))
        def submit():
            if any(v.get()==-1 for v in variables): messagebox.showwarning('Incomplete','Answer all questions.'); return
            score=sum(v.get()==q['answer_index'] for v,q in zip(variables,m['quiz'])); total=len(variables); db.save_quiz_score(self.user['id'],mid,score,total); pct=db.percent(score,total); messagebox.showinfo('Quiz result',f'{score}/{total} ({pct:.0f}%) — '+('Passed' if pct>=PASS_THRESHOLD else 'Try again')); self.progress()
        self.button(bottom,'Submit quiz',submit,True,anchor='e',pady=6)
    def progress(self):
        uid=self.user['id']; p=self.shell('Progress dashboard','Topic completion and quiz attempt history.'); self.meter(p,'Overall progress',db.overall(uid)); f=self.scroll(p)
        for m in ALL_MODULES:
            best=db.get_best_quiz_score(uid,m['id']); score=f'{best[0]}/{best[1]}' if best else 'Not attempted'; self.meter(f,m['title']+' | Best: '+score,db.percent(len(db.get_completed_topic_ids(uid,m['id'])),len(m['topics'])))
        ttk.Label(f,text='Quiz history',font=('Arial',15,'bold')).pack(anchor='w',pady=12)
        for r in db.quiz_history(uid): ttk.Label(f,text=f"{r['taken_at'][:16]}  |  Module {r['module_id']}  |  {r['score']}/{r['total']} ({db.percent(r['score'],r['total']):.0f}%)").pack(anchor='w')
    def certs(self):
        p=self.shell('Certificates','Complete all topics and pass each module quiz (70% or higher).'); f=self.scroll(p); uid=self.user['id']
        def claim(mid):
            try:
                path,status=issue(self.user,mid); messagebox.showinfo('Certificate','Certificate ready: '+str(path)); self.certs()
            except ImportError: messagebox.showerror('Missing Pillow','Install Pillow: python -m pip install pillow')
            except Exception as e: messagebox.showerror('Certificate',str(e))
        def save(path):
            dest=filedialog.asksaveasfilename(defaultextension='.png',initialfile=Path(path).name,filetypes=[('PNG image','*.png')]);
            if dest:
                try: shutil.copyfile(path,dest); messagebox.showinfo('Saved',dest)
                except OSError as e: messagebox.showerror('Error',str(e))
        existing={r['module_id']:r['file_path'] for r in db.certificates(uid)}
        for mid,title in [(m['id'],m['title']) for m in ALL_MODULES]+[(0,'Full course certificate')]:
            row=ttk.Frame(f,padding=8); row.pack(fill='x'); ttk.Label(row,text=title).pack(side='left');
            if mid in existing and Path(existing[mid]).exists(): self.button(row,'Save PNG',lambda path=existing[mid]:save(path),side='right')
            elif eligible(uid,mid): self.button(row,'Claim certificate',lambda mid=mid:claim(mid),True,side='right')
            else: ttk.Label(row,text='Locked').pack(side='right')
            ttk.Separator(f).pack(fill='x')
    def admin(self):
        p=self.shell('Admin dashboard','Read-only course statistics across all student accounts.'); rows=db.admin_rows(); avg=sum(r[2] for r in rows)/len(rows) if rows else 0; ttk.Label(p,text=f'Students: {len(rows)}     Certificates: {sum(r[4] for r in rows)}     Final certificates: {sum(r[5] for r in rows)}     Avg. progress: {avg:.1f}%',wraplength=760).pack(anchor='w',pady=10)
        tree=ttk.Treeview(p,columns=('name','date','progress','passed','certs'),show='headings'); tree.pack(fill='both',expand=True)
        for k,label,width in [('name','Username',150),('date','Joined',100),('progress','Completion',100),('passed','Modules passed',110),('certs','Certificates',90)]: tree.heading(k,text=label); tree.column(k,width=width)
        for name,date,pct,passed,certs,_ in rows: tree.insert('','end',values=(name,date,f'{pct:.1f}%',passed,certs))
