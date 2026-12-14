"""Conversation brain: intent + language + grounded answer + enquiry capture.
LLM is optional: if OPENAI_API_KEY / ANTHROPIC_API_KEY set, answers are polished by LLM
using ONLY retrieved facts; otherwise a safe template in the parent's language is used."""
import os,re
from .language import detect,NAMES
from .knowledge import KnowledgeBase
GREET={"en":"Hello, welcome to Aditya College admissions helpline. Ask me about fees, admissions, courses or hostel.","hi":"Namaste, admission helpline me aapka swagat hai. Fees, admission, course ya hostel ke baare me poochiye.","te":"Namaste, admission helpline ki swagatam. Fees, admission, course leda hostel gurinchi adagandi.","ta":"Vanakkam, admission helpline ku varaverkiren. Fees, admission, course alladhu hostel patri kelungal.","kn":"Namaskara, admission helpline ge swagata. Fees, admission, course athava hostel bagge keli.","ml":"Namaskaram, admission helpline lekku swagatham. Fees, admission, course allenkil hostel ne kurichu chodikkam.","bn":"Nomoskar, admission helpline e shagotom. Fees, admission, course ba hostel niye jiggesh korun.","mr":"Namaskar, admission helpline madhe swagat ahe. Fees, admission, course kinva hostel baddal vichara."}
FALLBACK={"en":"I could not find that. Our counsellor will call you back. Please share your name and course.","hi":"Ye jaankari nahi mili. Counsellor aapko call karenge. Apna naam aur course bataiye.","te":"Ee samacharam dorakaledu. Counsellor meeku call chestaru. Mee peru mariyu course cheppandi."}
kb=KnowledgeBase()
def answer(text:str,state:dict)->dict:
    lang=detect(text,state.get("language","en")); state["language"]=lang
    low=text.lower()
    if any(w in low for w in ["hello","hi","namaste","namaskar","vanakkam"] ) and len(low)<25:
        return {"reply":GREET.get(lang,GREET["en"]),"language":lang,"intent":"greeting","sources":[]}
    docs=kb.retrieve(text)
    if not docs:
        return {"reply":FALLBACK.get(lang,FALLBACK["en"]),"language":lang,"intent":"unknown","sources":[]}
    facts=" ".join(d["content"] for d in docs[:2])
    reply=_llm_polish(text,facts,lang) or facts
    intent="fees" if any("fee" in d["id"] for d in docs) else "enquiry"
    return {"reply":reply,"language":lang,"intent":intent,"sources":[d["id"] for d in docs]}
def _llm_polish(q,facts,lang):
    if not (os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY")): return None
    try:
        import httpx
        prompt=f"Answer in {NAMES.get(lang,'English')} (same language as parent), friendly, short for a phone call. Use ONLY these facts, do not invent fees/dates:\n{facts}\nQuestion: {q}"
        if os.getenv("OPENAI_API_KEY"):
            r=httpx.post("https://api.openai.com/v1/chat/completions",headers={"Authorization":f"Bearer {os.getenv('OPENAI_API_KEY')}"},json={"model":os.getenv("LLM_MODEL","gpt-4o-mini"),"messages":[{"role":"user","content":prompt}]},timeout=20)
            return r.json()["choices"][0]["message"]["content"]
    except Exception: return None
def extract_enquiry(text,state):
    m=re.search(r"\b[6-9]\d{9}\b",text)
    if m: state["phone"]=m.group(0)
    for c in ["CSE AI","CSE","ECE","EEE","Mechanical","Civil","MBA","M.Tech"]:
        if c.lower() in text.lower() and "course" not in state: state["course"]=c
    return state
