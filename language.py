"""Language detection: script ranges first, then keyword hints. Reply in parent's language."""
import re
SCRIPTS=[("te",r"[\u0C00-\u0C7F]"),("ta",r"[\u0B80-\u0BFF]"),("kn",r"[\u0C80-\u0CFF]"),("ml",r"[\u0D00-\u0D7F]"),("bn",r"[\u0980-\u09FF]"),("hi",r"[\u0900-\u097F]"),("pa",r"[\u0A00-\u0A7F]"),("gu",r"[\u0A80-\u0AFF]"),("or",r"[\u0B00-\u0B7F]")]
HINTS={"te":["meeru","entha","fees entha","admission kavali","cheppandi"],"ta":["evlo","enna","sollunga","kattanam"],"kn":["eshtu","heli","beku"],"ml":["ethra","parayu","venam"],"hi":["kitna","kya","bataiye","chahiye","fees kitni"],"mr":["kiti","sanga","pahije"],"bn":["koto","bolun","chai"]}
NAMES={"en":"English","hi":"Hindi","te":"Telugu","ta":"Tamil","kn":"Kannada","ml":"Malayalam","bn":"Bengali","mr":"Marathi","pa":"Punjabi","gu":"Gujarati","or":"Odia"}
# Twilio <Say> / speech-recognition locales (Amazon Polly via Twilio)
TWILIO_LOCALE={"en":"en-IN","hi":"hi-IN","te":"te-IN","ta":"ta-IN","kn":"kn-IN","ml":"ml-IN","bn":"bn-IN","mr":"mr-IN"}
def detect(text:str,default="en")->str:
    if not text: return default
    for code,pat in SCRIPTS:
        if re.search(pat,text): return code
    low=text.lower()
    for code,words in HINTS.items():
        if any(w in low for w in words): return code
    return default
