from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Optional
import sqlite3, os
from datetime import datetime, date, timedelta

DB = os.getenv('INDUSTRYFLOW_DB', os.path.join(os.path.dirname(__file__), 'industryflow.db'))
app = FastAPI(title='IndustryFlow AI API', version='1.0.0')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])

def db():
    conn=sqlite3.connect(DB); conn.row_factory=sqlite3.Row; return conn
def rows(sql,args=()):
    with db() as c: return [dict(r) for r in c.execute(sql,args).fetchall()]
def one(sql,args=()):
    with db() as c:
        r=c.execute(sql,args).fetchone(); return dict(r) if r else None

def init():
    with db() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, name TEXT NOT NULL, sku TEXT UNIQUE NOT NULL, category TEXT NOT NULL, quantity INTEGER NOT NULL DEFAULT 0, threshold INTEGER NOT NULL DEFAULT 10, unit TEXT NOT NULL DEFAULT 'units', updated_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS transactions(id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL, type TEXT NOT NULL, quantity INTEGER NOT NULL, note TEXT, created_at TEXT NOT NULL, FOREIGN KEY(product_id) REFERENCES products(id));
        CREATE TABLE IF NOT EXISTS employees(id INTEGER PRIMARY KEY, name TEXT NOT NULL, employee_code TEXT UNIQUE, department TEXT, role TEXT, status TEXT DEFAULT 'Present');
        CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY, name TEXT, company TEXT, email TEXT, phone TEXT, stage TEXT, value REAL, follow_up TEXT);
        CREATE TABLE IF NOT EXISTS suppliers(id INTEGER PRIMARY KEY, name TEXT, contact TEXT, email TEXT, lead_time INTEGER);
        CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, order_no TEXT, supplier TEXT, items TEXT, amount REAL, status TEXT, expected_date TEXT);
        CREATE TABLE IF NOT EXISTS notifications(id INTEGER PRIMARY KEY, kind TEXT, priority TEXT, title TEXT, detail TEXT, record_id INTEGER, resolved INTEGER DEFAULT 0, created_at TEXT);
        CREATE TABLE IF NOT EXISTS activity(id INTEGER PRIMARY KEY, message TEXT, created_at TEXT);
        ''')
        if c.execute('SELECT COUNT(*) FROM products').fetchone()[0]==0:
            products=[('Industrial Motor 5HP','MTR-501','Machinery',8,12,'units'),('Hydraulic Pump','PMP-204','Machinery',24,10,'units'),('Safety Gloves (L)','PPE-110','Safety',145,50,'pairs'),('Steel Sheet 2mm','STL-208','Raw Materials',32,40,'sheets'),('Ball Bearing 6205','BRG-620','Components',16,20,'units'),('Copper Wire 2.5mm','WIR-025','Electrical',210,100,'m'),('Coolant Concentrate','CLT-015','Chemicals',6,15,'L'),('Welding Rod 3.2mm','WLD-032','Consumables',78,40,'kg'),('Air Compressor Filter','FLT-401','Maintenance',13,10,'units'),('Pneumatic Valve','VLV-115','Components',9,12,'units'),('Aluminium Bar 20mm','ALU-020','Raw Materials',64,30,'bars'),('Hard Hat - Yellow','PPE-205','Safety',42,25,'units'),('Gearbox Assembly','GBX-300','Machinery',5,8,'units'),('Cutting Disc 125mm','CDS-125','Consumables',185,60,'units'),('Sensor Module X2','SNS-772','Electronics',27,15,'units')]
            now=datetime.now().isoformat(timespec='minutes')
            c.executemany('INSERT INTO products(name,sku,category,quantity,threshold,unit,updated_at) VALUES(?,?,?,?,?,?,?)',[(a,b,d,e,f,g,now) for a,b,d,e,f,g in products])
            employees=[('Maya Patel','EMP-1001','Operations','Shift lead'),('Arjun Rao','EMP-1002','Production','Machine operator'),('Leah Chen','EMP-1003','Warehouse','Inventory associate'),('Noah Williams','EMP-1004','Quality','Quality analyst'),('Aisha Khan','EMP-1005','Production','Assembly technician'),('Lucas Martin','EMP-1006','Logistics','Coordinator'),('Priya Nair','EMP-1007','Finance','Analyst'),('Ethan Brooks','EMP-1008','Maintenance','Technician'),('Sofia Garcia','EMP-1009','Sales','Account manager'),('Dev Shah','EMP-1010','Warehouse','Forklift operator')]
            c.executemany('INSERT INTO employees(name,employee_code,department,role,status) VALUES(?,?,?,?,?)',[(n,code,d,r,'Absent' if i in (5,8) else 'Present') for i,(n,code,d,r) in enumerate(employees)])
            customers=[('Northstar Manufacturing','Northstar','ops@northstar.example','+1 555 0134','Negotiation',48200,3),('BluePeak Systems','BluePeak','supply@bluepeak.example','+1 555 0188','Qualified',27500,1),('Everwell Industrial','Everwell','purchasing@everwell.example','+1 555 0162','Proposal',63800,5),('Forge & Field Co.','Forge & Field','hello@forgefield.example','+1 555 0191','New lead',12400,0),('Atlas Automation','Atlas','procurement@atlas.example','+1 555 0142','Qualified',31800,8),('Meridian Works','Meridian','team@meridian.example','+1 555 0176','Proposal',41200,2),('Cobalt Engineering','Cobalt','sales@cobalt.example','+1 555 0123','New lead',8600,4),('Redwood Components','Redwood','buy@redwood.example','+1 555 0118','Negotiation',55700,1),('Summit Fabrication','Summit','contact@summit.example','+1 555 0107','Qualified',22400,7),('Pioneer Dynamics','Pioneer','pioneer@example.com','+1 555 0155','Proposal',36200,0)]
            today=date.today()
            c.executemany('INSERT INTO customers(name,company,email,phone,stage,value,follow_up) VALUES(?,?,?,?,?,?,?)',[(n,co,e,p,s,v,(today+timedelta(days=d)).isoformat()) for n,co,e,p,s,v,d in customers])
            c.executemany('INSERT INTO suppliers(name,contact,email,lead_time) VALUES(?,?,?,?)',[('Apex Industrial Supply','R. Morgan','orders@apex.example',7),('Metro Components','S. Lee','sales@metro.example',4),('Crown Materials','D. Wilson','service@crown.example',12),('Pacific Safety Group','N. Brooks','orders@pacific.example',3),('Precision Parts Co.','A. Gomez','supply@precision.example',8)])
            orders=[('PO-2401','Apex Industrial Supply','Hydraulic Pump × 12',18400,'In Transit',5),('PO-2402','Metro Components','Ball Bearing 6205 × 80',6400,'Processing',2),('PO-2403','Crown Materials','Steel Sheet 2mm × 60',22100,'Placed',8),('PO-2404','Pacific Safety Group','Safety Gloves × 200',3800,'Delivered',-2),('PO-2405','Precision Parts Co.','Gearbox Assembly × 6',31200,'Dispatched',1),('PO-2406','Apex Industrial Supply','Industrial Motor 5HP × 4',12800,'In Transit',-1),('PO-2407','Metro Components','Pneumatic Valve × 25',5200,'Processing',4),('PO-2408','Crown Materials','Aluminium Bar 20mm × 100',9700,'Placed',10),('PO-2409','Pacific Safety Group','Hard Hat × 50',1450,'Delivered',-4),('PO-2410','Precision Parts Co.','Sensor Module X2 × 18',8640,'Dispatched',3)]
            c.executemany('INSERT INTO orders(order_no,supplier,items,amount,status,expected_date) VALUES(?,?,?,?,?,?)',[(n,s,it,a,st,(today+timedelta(days=d)).isoformat()) for n,s,it,a,st,d in orders])
            c.execute('INSERT INTO activity(message,created_at) VALUES(?,?)',('Demo workspace initialized with sample operational data',now))
        c.commit()
init()

class ProductIn(BaseModel): name:str; sku:str; category:str; quantity:int=Field(ge=0); threshold:int=Field(ge=0); unit:str='units'
class ProductEdit(BaseModel): name:Optional[str]=None; sku:Optional[str]=None; category:Optional[str]=None; threshold:Optional[int]=None; unit:Optional[str]=None
class Move(BaseModel): product_id:int; type:str; quantity:int=Field(gt=0); note:Optional[str]=None
class EmployeeIn(BaseModel): name:str; employee_code:str; department:str; role:str='Staff'
class CustomerIn(BaseModel): name:str; company:str=''; email:str=''; phone:str=''; stage:str='New lead'; value:float=0; follow_up:Optional[str]=None
class StatusIn(BaseModel): status:str

@app.get('/api/health')
def health(): return {'ok':True,'updated_at':datetime.now().isoformat(timespec='seconds')}
@app.get('/api/dashboard')
def dashboard():
    p=rows('SELECT * FROM products'); low=[x for x in p if x['quantity']<=x['threshold']]
    return {'employees':one('SELECT COUNT(*) n FROM employees')['n'],'present':one("SELECT COUNT(*) n FROM employees WHERE status='Present'")['n'],'absent':one("SELECT COUNT(*) n FROM employees WHERE status='Absent'")['n'],'products':len(p),'low_stock':len(low),'customers':one('SELECT COUNT(*) n FROM customers')['n'],'pending_orders':one("SELECT COUNT(*) n FROM orders WHERE status!='Delivered'")['n'],'inventory_value':sum(x['quantity']*({'Machinery':780,'Components':94,'Raw Materials':34,'Safety':18,'Electrical':9,'Chemicals':22,'Consumables':12,'Maintenance':85,'Electronics':142}.get(x['category'],30)) for x in p),'low_items':low,'recent':rows('SELECT * FROM activity ORDER BY id DESC LIMIT 6'),'updated_at':datetime.now().isoformat(timespec='seconds')}
@app.get('/api/products')
def products(q:str=''):
    return rows('SELECT * FROM products WHERE name LIKE ? OR sku LIKE ? OR category LIKE ? ORDER BY name', (f'%{q}%',)*3)
@app.post('/api/products')
def add_product(p:ProductIn):
    try:
        with db() as c:
            cur=c.execute('INSERT INTO products(name,sku,category,quantity,threshold,unit,updated_at) VALUES(?,?,?,?,?,?,?)',(p.name,p.sku,p.category,p.quantity,p.threshold,p.unit,datetime.now().isoformat(timespec='minutes'))); pid=cur.lastrowid
            c.execute('INSERT INTO activity(message,created_at) VALUES(?,?)',(f'Product added: {p.name}',datetime.now().isoformat(timespec='minutes'))); c.commit()
        if p.quantity<=p.threshold: alert('Low stock', 'High',f'{p.name} is at {p.quantity} {p.unit}; reorder point is {p.threshold}.',pid)
        return one('SELECT * FROM products WHERE id=?',(pid,))
    except sqlite3.IntegrityError: raise HTTPException(409,'SKU already exists')
@app.patch('/api/products/{pid}')
def edit_product(pid:int,p:ProductEdit):
    data=p.model_dump(exclude_none=True)
    if not data: return one('SELECT * FROM products WHERE id=?',(pid,))
    data['updated_at']=datetime.now().isoformat(timespec='minutes')
    try:
        with db() as c: c.execute('UPDATE products SET '+','.join(f'{k}=?' for k in data)+' WHERE id=?',(*data.values(),pid)); c.commit()
    except sqlite3.IntegrityError: raise HTTPException(409,'SKU already exists')
    if not one('SELECT * FROM products WHERE id=?',(pid,)): raise HTTPException(404,'Product not found')
    return one('SELECT * FROM products WHERE id=?',(pid,))
@app.delete('/api/products/{pid}')
def delete_product(pid:int):
    with db() as c: c.execute('DELETE FROM products WHERE id=?',(pid,)); c.commit()
    return {'ok':True}
@app.post('/api/transactions')
def move_stock(m:Move):
    if m.type not in ('Stock in','Stock out'): raise HTTPException(400,'Type must be Stock in or Stock out')
    with db() as c:
        p=c.execute('SELECT * FROM products WHERE id=?',(m.product_id,)).fetchone()
        if not p: raise HTTPException(404,'Product not found')
        new=p['quantity']+(m.quantity if m.type=='Stock in' else -m.quantity)
        if new<0: raise HTTPException(400,'Stock out exceeds available quantity')
        now=datetime.now().isoformat(timespec='minutes')
        c.execute('UPDATE products SET quantity=?,updated_at=? WHERE id=?',(new,now,m.product_id)); c.execute('INSERT INTO transactions(product_id,type,quantity,note,created_at) VALUES(?,?,?,?,?)',(m.product_id,m.type,m.quantity,m.note,now)); c.execute('INSERT INTO activity(message,created_at) VALUES(?,?)',(f'{m.type}: {m.quantity} {p["unit"]} · {p["name"]}',now)); c.commit()
    if new<=p['threshold']: alert('Low stock','High',f'{p["name"]} is at {new} {p["unit"]}; reorder point is {p["threshold"]}.',m.product_id)
    else: resolve_alert(m.product_id)
    return one('SELECT * FROM products WHERE id=?',(m.product_id,))
def alert(kind,priority,title,record):
    with db() as c:
        if not c.execute('SELECT 1 FROM notifications WHERE kind=? AND record_id=? AND resolved=0',(kind,record)).fetchone(): c.execute('INSERT INTO notifications(kind,priority,title,detail,record_id,created_at) VALUES(?,?,?,?,?,?)',(kind,priority,title,title,record,datetime.now().isoformat(timespec='minutes'))); c.commit()
def resolve_alert(record):
    with db() as c: c.execute("UPDATE notifications SET resolved=1 WHERE kind='Low stock' AND record_id=?",(record,)); c.commit()
@app.get('/api/transactions')
def transactions(): return rows('SELECT t.*,p.name product,p.sku FROM transactions t JOIN products p ON p.id=t.product_id ORDER BY t.id DESC LIMIT 100')
@app.get('/api/employees')
def employees(): return rows('SELECT * FROM employees ORDER BY name')
@app.post('/api/employees')
def add_employee(x:EmployeeIn):
    with db() as c:
        try: c.execute('INSERT INTO employees(name,employee_code,department,role,status) VALUES(?,?,?,?,?)',(x.name,x.employee_code,x.department,x.role,'Absent')); c.commit()
        except sqlite3.IntegrityError: raise HTTPException(409,'Employee ID already exists')
    return {'ok':True}
@app.patch('/api/employees/{eid}/attendance')
def attendance(eid:int):
    with db() as c: c.execute("UPDATE employees SET status=CASE status WHEN 'Present' THEN 'Absent' ELSE 'Present' END WHERE id=?",(eid,)); c.commit()
    return {'ok':True}
@app.get('/api/customers')
def customers(): return rows('SELECT * FROM customers ORDER BY name')
@app.post('/api/customers')
def add_customer(x:CustomerIn):
    with db() as c: c.execute('INSERT INTO customers(name,company,email,phone,stage,value,follow_up) VALUES(?,?,?,?,?,?,?)',(x.name,x.company,x.email,x.phone,x.stage,x.value,x.follow_up)); c.commit()
    return {'ok':True}
@app.get('/api/suppliers')
def suppliers(): return rows('SELECT * FROM suppliers ORDER BY name')
@app.get('/api/orders')
def orders(): return rows('SELECT * FROM orders ORDER BY expected_date')
@app.patch('/api/orders/{oid}')
def update_order(oid:int,s:StatusIn):
    if s.status not in ['Placed','Processing','Dispatched','In Transit','Delivered']: raise HTTPException(400,'Invalid status')
    with db() as c: c.execute('UPDATE orders SET status=? WHERE id=?',(s.status,oid)); c.commit()
    return {'ok':True}
@app.get('/api/notifications')
def notifications():
    overdue=rows("SELECT id,name,company,follow_up FROM customers WHERE follow_up<=?",(date.today().isoformat(),))
    for x in overdue: alert('Follow-up','Medium',f'Follow-up overdue: {x["name"]} · {x["company"]}',10000+x['id'])
    for x in rows("SELECT id,order_no,expected_date FROM orders WHERE expected_date<? AND status!='Delivered'",(date.today().isoformat(),)): alert('Delayed order','High',f'{x["order_no"]} is past its expected delivery date.',20000+x['id'])
    return rows('SELECT * FROM notifications WHERE resolved=0 ORDER BY CASE priority WHEN \'High\' THEN 0 ELSE 1 END, id DESC')
@app.post('/api/notifications/{nid}/resolve')
def resolve(nid:int):
    with db() as c: c.execute('UPDATE notifications SET resolved=1 WHERE id=?',(nid,)); c.commit()
    return {'ok':True}
@app.get('/api/analytics')
def analytics():
    cats=rows('SELECT category, SUM(quantity) quantity FROM products GROUP BY category ORDER BY category')
    stages=rows('SELECT stage,COUNT(*) count,SUM(value) value FROM customers GROUP BY stage')
    order_status=rows('SELECT status,COUNT(*) count FROM orders GROUP BY status')
    movement=rows("SELECT substr(created_at,1,10) day, SUM(CASE WHEN type='Stock in' THEN quantity ELSE 0 END) stock_in, SUM(CASE WHEN type='Stock out' THEN quantity ELSE 0 END) stock_out FROM transactions WHERE created_at>=date('now','-6 day') GROUP BY day ORDER BY day")
    return {'categories':cats,'stages':stages,'order_status':order_status,'movement':movement}
@app.get('/api/reports.csv')
def report():
    from fastapi.responses import StreamingResponse
    import csv,io
    output=io.StringIO(); w=csv.writer(output); w.writerow(['SKU','Product','Category','Quantity','Reorder point','Unit','Last updated'])
    for p in rows('SELECT sku,name,category,quantity,threshold,unit,updated_at FROM products'): w.writerow([p[k] for k in ['sku','name','category','quantity','threshold','unit','updated_at']])
    from fastapi.responses import Response
    return Response(output.getvalue(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename="industryflow-inventory.csv"'})
@app.get('/api/insights')
def insights():
    p=rows('SELECT * FROM products'); low=[x for x in p if x['quantity']<=x['threshold']]
    pipeline=one("SELECT COUNT(*) n FROM customers WHERE stage IN ('Proposal','Negotiation')")['n']
    present=one("SELECT COUNT(*) n FROM employees WHERE status='Present'")['n']
    total=one('SELECT COUNT(*) n FROM employees')['n']
    low_text=('Review replenishment for '+', '.join(x['name'] for x in low[:4])+'.' if low else 'No products are currently below their reorder points.')+' This is a threshold-based operational signal, not a demand forecast.'
    return {'items':[{'title':f'{len(low)} products need a stock review','text':low_text,'tone':'amber' if low else 'green'},{'title':'Customer pipeline opportunity','text':f'{pipeline} accounts are in proposal or negotiation. Review follow-up dates to keep active opportunities moving.','tone':'blue'},{'title':'Attendance snapshot','text':f'{present} of {total} employees are marked present. Attendance reflects the current demo roster.','tone':'blue'}]}

# In the container deployment, FastAPI serves the built frontend and API from
# one origin. Local Vite development continues to use its own dev server.
FRONTEND_DIST=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','dist'))
if os.path.isdir(FRONTEND_DIST):
    app.mount('/',StaticFiles(directory=FRONTEND_DIST,html=True),name='frontend')
