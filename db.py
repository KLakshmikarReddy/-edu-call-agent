"""SQLite CRM: every call enquiry is captured for counsellor follow-up."""
import sqlite3,pathlib,datetime,json
DB=pathlib.Path(__file__).parent.parent/"data"/"crm.db"
def conn():
    DB.parent.mkdir(exist_ok=True); c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS enquiries(id INTEGER PRIMARY KEY,created TEXT,phone TEXT,name TEXT,course TEXT,language TEXT,intent TEXT,transcript TEXT,status TEXT DEFAULT 'new')")
    return c
def save(phone,name,course,language,intent,transcript):
    c=conn(); cur=c.execute("INSERT INTO enquiries(created,phone,name,course,language,intent,transcript) VALUES(?,?,?,?,?,?,?)",(datetime.datetime.utcnow().isoformat(),phone,name,course,language,intent,transcript)); c.commit(); return cur.lastrowid
def list_enquiries(limit=100):
    c=conn(); return [dict(r) for r in c.execute("SELECT * FROM enquiries ORDER BY id DESC LIMIT ?",(limit,))]
