from flask import Flask, render_template, request, jsonify
import fitz, re, math
from collections import Counter
from werkzeug.utils import secure_filename
from pathlib import Path

app=Flask(__name__)
app.config["MAX_CONTENT_LENGTH"]=20*1024*1024
STOP=set("a an the and or but if while with without of at by for from to in on into is are was were be been being it its this that these those as not no can could should would may might will do does did have has had who which what when where why how than then also such very more most less many much some any all each every both few other another about over under between through during before after because therefore however".split())

def clean(t):
    return re.sub(r"\\s+"," ",re.sub(r"-\\s*\\n\\s*","",t)).strip()
def sentences(t):
    return [s.strip() for s in re.split(r'(?<=[.!?])\\s+(?=[A-Z0-9“"])',t) if len(s.split())>=7]
def keywords(t,n=8):
    w=re.findall(r"[A-Za-z][A-Za-z'-]{2,}",t.lower())
    return [x.title() for x,_ in Counter(x for x in w if x not in STOP).most_common(n)]
def summary(t,n=8):
    ss=sentences(t)
    if not ss: return t[:1200]
    f=Counter(x for x in re.findall(r"[A-Za-z][A-Za-z'-]{2,}",t.lower()) if x not in STOP)
    m=max(f.values(),default=1); scored=[]
    for i,s in enumerate(ss):
        ws=re.findall(r"[A-Za-z][A-Za-z'-]{2,}",s.lower())
        score=sum(f[x]/m for x in ws if x not in STOP)/math.sqrt(max(1,len(ws)))
        scored.append((score*(1+.15*(1-i/max(1,len(ss)))),i,s))
    return " ".join(x[2] for x in sorted(sorted(scored,reverse=True)[:n],key=lambda x:x[1]))
def visual(title,words):
    title=re.sub(r"[^A-Za-z0-9 &-]","",title)[:36] or "PDF Topic"
    nodes=[]
    for word,(x,y) in zip(words[:4],[(110,125),(330,125),(110,250),(330,250)]):
        word=re.sub(r"[^A-Za-z0-9 &-]","",word)[:18]
        nodes.append(f'<rect x="{x-76}" y="{y-27}" width="152" height="54" rx="13" fill="white" stroke="#b9c8ff" stroke-width="2"/><text x="{x}" y="{y+5}" text-anchor="middle" font-size="13" font-family="Arial" fill="#27346b">{word}</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 340"><defs><linearGradient id="g"><stop stop-color="#eef2ff"/><stop offset="1" stop-color="#f5eaff"/></linearGradient></defs><rect width="440" height="340" rx="24" fill="url(#g)"/><text x="220" y="36" text-anchor="middle" font-size="16" font-weight="bold" font-family="Arial" fill="#28356d">{title}</text><path d="M220 62V83M110 83H330M110 83V98M330 83V98M110 180V222M330 180V222" fill="none" stroke="#8797df" stroke-width="2"/>{''.join(nodes)}<text x="220" y="325" text-anchor="middle" font-size="10" font-family="Arial" fill="#6b7280">Concept map generated from PDF keywords</text></svg>'

@app.route("/")
def home(): return render_template("index.html")
@app.route("/summarize",methods=["POST"])
def process():
    f=request.files.get("pdf")
    if not f or not f.filename or not f.filename.lower().endswith(".pdf"): return jsonify(error="Please upload a valid PDF file."),400
    try:
        data=f.read()
        pdf=fitz.open(stream=data,filetype="pdf")
        pages=pdf.page_count
        text=clean(" ".join(p.get_text("text") for p in pdf))
        pdf.close()
        if len(text)<80: return jsonify(error="Not enough selectable text found. This may be a scanned PDF; OCR is not included in this version."),422
        keys=keywords(text)
        ss=sentences(text)
        points=sorted(ss,key=lambda s:sum(k.lower() in s.lower() for k in keys),reverse=True)[:5]
        name=secure_filename(f.filename)
        return jsonify(filename=name,title=Path(name).stem.replace("_"," ").title(),pages=pages,word_count=len(text.split()),summary=summary(text),keywords=keys,key_points=points,visual_svg=visual(Path(name).stem.replace("_"," ").title(),keys))
    except Exception: return jsonify(error="The PDF could not be processed. Try another readable PDF."),500
@app.errorhandler(413)
def too_big(e): return jsonify(error="File is larger than 20 MB."),413
if __name__=="__main__": app.run(debug=True)
