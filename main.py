"""EduCall Agent API: Twilio Voice webhook + chat API + admin dashboard."""
from fastapi import FastAPI,Request,Form
from fastapi.responses import Response,HTMLResponse,JSONResponse
from fastapi.staticfiles import StaticFiles
import pathlib
from .agent import answer,extract_enquiry,GREET
from .language import TWILIO_LOCALE
from . import db
app=FastAPI(title="EduCall Agent",description="Multilingual AI calling agent for admissions & fees")
sessions={}
def twiml(say,lang="en",gather=True):
    loc=TWILIO_LOCALE.get(lang,"en-IN")
    g=f'<Gather input="speech" language="{loc}" speechTimeout="auto" action="/voice/respond" method="POST"><Say language="{loc}">{say}</Say></Gather>' if gather else f'<Say language="{loc}">{say}</Say>'
    return Response(f'<?xml version="1.0" encoding="UTF-8"?><Response>{g}</Response>',media_type="application/xml")
@app.get("/health")
def health(): return {"status":"ok","service":"edu-call-agent"}
@app.post("/voice/incoming")
async def incoming(CallSid:str=Form(""),From:str=Form("")):
    sessions[CallSid]={"language":"en","phone":From,"transcript":[]}
    return twiml(GREET["en"]+" You can speak in Hindi, Telugu, Tamil, Kannada, Malayalam, Bengali, Marathi or English.")
@app.post("/voice/respond")
async def respond(CallSid:str=Form(""),SpeechResult:str=Form(""),From:str=Form("")):
    st=sessions.setdefault(CallSid,{"language":"en","phone":From,"transcript":[]})
    st["transcript"].append(SpeechResult); extract_enquiry(SpeechResult,st)
    out=answer(SpeechResult,st); st["transcript"].append(out["reply"])
    if any(w in SpeechResult.lower() for w in ["bye","thank","dhanyavad","nandri","shukriya"]):
        db.save(st.get("phone"),st.get("name"),st.get("course"),out["language"],out["intent"]," | ".join(st["transcript"]))
        return twiml(out["reply"]+" Thank you. Our counsellor will contact you.",out["language"],gather=False)
    return twiml(out["reply"],out["language"])
@app.post("/api/chat")
async def chat(req:Request):
    body=await req.json(); sid=body.get("session_id","web")
    st=sessions.setdefault(sid,{"language":"en","transcript":[]})
    extract_enquiry(body.get("message",""),st); out=answer(body.get("message",""),st)
    if body.get("save_enquiry"):
        out["enquiry_id"]=db.save(body.get("phone") or st.get("phone"),body.get("name"),st.get("course"),out["language"],out["intent"],body.get("message",""))
    return out
@app.get("/api/enquiries")
def enquiries(): return db.list_enquiries()
@app.get("/",response_class=HTMLResponse)
def home(): return (pathlib.Path(__file__).parent.parent/"frontend"/"index.html").read_text()
