import tkinter as tk
from tkinter import ttk, messagebox
import math, operator, sqlite3, threading, json
from urllib.request import urlopen
from pathlib import Path
from contextlib import closing
from config import BASE

class BankAccount:
    def __init__(self,owner,balance=0): self.owner=owner; self._balance=balance
    @property
    def balance(self): return self._balance
    def deposit(self,amount):
        if not math.isfinite(amount) or amount<=0: raise ValueError('Deposit must be positive.')
        self._balance+=amount
    def withdraw(self,amount):
        if not math.isfinite(amount) or not 0<amount<=self._balance: raise ValueError('Invalid amount or insufficient balance.')
        self._balance-=amount
class SavingsAccount(BankAccount):
    def __init__(self,owner,balance=0,interest_rate=.02):
        super().__init__(owner,balance); self.interest_rate=interest_rate
    def deposit(self,amount):
        super().deposit(amount); self._balance+=amount*self.interest_rate

TITLES=['Calculator','Number and Factorial Toolkit','Contact Book','Notes App','Bank Account Simulator','Student Database Manager','Live Joke Fetcher']
def launch(parent,mid,user):
    w=tk.Toplevel(parent); w.title(TITLES[mid-1]); w.geometry('650x520'); w.transient(parent)
    f=ttk.Frame(w,padding=20); f.pack(fill='both',expand=True)
    ttk.Label(f,text=TITLES[mid-1],font=('Arial',20,'bold')).pack(pady=(0,15))
    def field(label):
        ttk.Label(f,text=label).pack(anchor='w'); e=ttk.Entry(f); e.pack(fill='x',pady=(0,8)); return e
    def btn(label,fn):
        def safe():
            try: fn()
            except Exception as e: messagebox.showerror('Error',str(e),parent=w)
        return ttk.Button(f,text=label,command=safe).pack(fill='x',pady=3)
    result=tk.StringVar(value='');
    def output(): ttk.Label(f,textvariable=result,wraplength=570,justify='left').pack(fill='x',pady=12)
    if mid==1:
        a=field('First number'); b=field('Second number'); op=ttk.Combobox(f,values=['+','-','*','/','%','**'],state='readonly'); op.set('+'); op.pack(fill='x')
        ops={'+':operator.add,'-':operator.sub,'*':operator.mul,'/':operator.truediv,'%':operator.mod,'**':operator.pow}
        btn('Calculate',lambda:result.set(str(ops[op.get()](float(a.get()),float(b.get()))))); output()
    elif mid==2:
        n=field('Enter a non-negative integer (0-1000)')
        def calc():
            v=int(n.get())
            if not 0<=v<=1000: raise ValueError('Use 0 to 1000.')
            prime=v>=2 and all(v%i for i in range(2,math.isqrt(v)+1))
            result.set('Even' if v%2==0 else 'Odd'); result.set(result.get()+f' | Prime: {prime}\nFactorial: {math.factorial(v)}')
        btn('Analyse',calc); output()
    elif mid==3:
        name=field('Name'); phone=field('Phone'); contacts=[]; box=tk.Listbox(f); box.pack(fill='both',expand=True)
        def refresh():
            box.delete(0,'end')
            for c in contacts: box.insert('end',c['name']+' — '+c['phone'])
        def add():
            if not name.get().strip() or not phone.get().strip(): raise ValueError('Enter name and phone.')
            contacts.append({'name':name.get(),'phone':phone.get()}); refresh()
        def delete():
            if not box.curselection(): raise ValueError('Select a contact.')
            contacts.pop(box.curselection()[0]); refresh()
        btn('Add contact',add); btn('Delete selected',delete)
    elif mid==4:
        path=BASE/'data'/('notes_%d.txt'%user['id']); text=tk.Text(f,height=12,wrap='word'); text.pack(fill='both',expand=True)
        def load():
            text.delete('1.0','end'); text.insert('1.0',path.read_text(encoding='utf-8') if path.exists() else '')
        def save(): path.parent.mkdir(exist_ok=True); path.write_text(text.get('1.0','end-1c'),encoding='utf-8'); result.set('Saved to '+path.name)
        btn('Save notes',save); btn('Load notes',load); output(); load()
    elif mid==5:
        account=SavingsAccount(user['username']); amount=field('Amount (savings deposit adds 2% bonus)')
        def change(fn): fn(float(amount.get())); result.set(f'Balance: {account.balance:.2f}')
        btn('Deposit',lambda:change(account.deposit)); btn('Withdraw',lambda:change(account.withdraw)); result.set('Balance: 0.00'); output()
    elif mid==6:
        path=BASE/'data'/('mini_students_%d.db'%user['id']); path.parent.mkdir(exist_ok=True)
        def query(sql,args=()):
            with closing(sqlite3.connect(path)) as c:
                with c: return c.execute(sql,args).fetchall()
        query('CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY,name TEXT,marks REAL)')
        name=field('Student name'); marks=field('Marks (0-100)'); box=tk.Listbox(f); box.pack(fill='both',expand=True); rows=[]
        def refresh():
            rows[:]=query('SELECT * FROM students ORDER BY id'); box.delete(0,'end')
            for i,n,m in rows: box.insert('end',f'{i}: {n} — {m:g}')
        def values():
            n=name.get().strip(); m=float(marks.get())
            if not n or not 0<=m<=100: raise ValueError('Enter name and marks 0-100.')
            return n,m
        def selected():
            if not box.curselection(): raise ValueError('Select a row.')
            return rows[box.curselection()[0]][0]
        def add(): query('INSERT INTO students(name,marks) VALUES(?,?)',values()); refresh()
        def update(): query('UPDATE students SET name=?,marks=? WHERE id=?',(*values(),selected())); refresh()
        def delete(): query('DELETE FROM students WHERE id=?',(selected(),)); refresh()
        btn('Add',add); btn('Update selected',update); btn('Delete selected',delete); refresh()
    else:
        import queue
        q=queue.Queue(); busy=[False]
        def fetch():
            if busy[0]: return
            busy[0]=True; result.set('Fetching joke...')
            def worker():
                try:
                    with urlopen('https://official-joke-api.appspot.com/random_joke',timeout=10) as r: d=json.load(r)
                    q.put(d['setup']+'\n\n'+d['punchline'])
                except Exception: q.put('Unable to fetch a joke. Check your internet connection and try again.')
            def poll():
                try: result.set(q.get_nowait()); busy[0]=False
                except queue.Empty: w.after(100,poll)
            threading.Thread(target=worker,daemon=True).start(); poll()
        btn('Fetch a random joke',fetch); output()
    return w
