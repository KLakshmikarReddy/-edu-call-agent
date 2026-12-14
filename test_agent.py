from app.language import detect
from app.agent import answer,extract_enquiry
from app.knowledge import KnowledgeBase
def test_detect_scripts():
    assert detect("ఫీజు ఎంత?")=="te"; assert detect("फीस कितनी है?")=="hi"; assert detect("கட்டணம் எவ்வளவு?")=="ta"
    assert detect("fees entha")=="te"; assert detect("What is the fee?")=="en"
def test_fees_grounded():
    out=answer("What is B.Tech fees?",{}); assert "65,000" in out["reply"] and out["intent"]=="fees"
def test_telugu_reply_language():
    out=answer("fees entha cheppandi",{}); assert out["language"]=="te"
def test_unknown_no_invent():
    out=answer("xyzzy quantum moon",{}); assert out["intent"]=="unknown"
def test_enquiry_extract():
    st=extract_enquiry("I want CSE AI, call 9876543210",{}); assert st["course"]=="CSE AI" and st["phone"]=="9876543210"
def test_kb_retrieve():
    assert KnowledgeBase().retrieve("admission documents")[0]["id"]=="admission"
