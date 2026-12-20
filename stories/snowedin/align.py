import os,re,json,sys,difflib,pocketsphinx
from pocketsphinx import Decoder
d=os.path.join(os.path.dirname(pocketsphinx.__file__),'model','en-us')
dec=Decoder(hmm=os.path.join(d,'en-us'),lm=os.path.join(d,'en-us.lm.bin'),dict=os.path.join(d,'cmudict-en-us.dict'),samprate=16000,loglevel='FATAL')
def rec(raw):
    out=[];n=len(raw)//32000;step=15
    for s in range(0,n+1,step):
        ch=raw[s*32000:(s+step)*32000]
        if len(ch)<3200:break
        dec.start_utt();dec.process_raw(ch,full_utt=True);dec.end_utt()
        for g in dec.seg():
            w=g.word.split('(')[0]
            if w.startswith('<') or w.startswith('[') or w=='(NULL)':continue
            out.append((w,s+g.start_frame/100,s+g.end_frame/100))
    return out
def align(raw,text,dur):
    r=rec(raw);sw=re.findall(r"[a-z']+",text.lower())
    sm=difflib.SequenceMatcher(None,sw,[x[0] for x in r],autojunk=False);tm=[None]*len(sw)
    for a,b,k in sm.get_matching_blocks():
        for j in range(k):tm[a+j]=r[b+j][1:]
    # interpolate
    for i in range(len(sw)):
        if tm[i] is None:
            pa=max([k for k in range(i) if tm[k]],default=None);nb=min([k for k in range(i+1,len(sw)) if tm[k]],default=None)
            s0=tm[pa][1] if pa is not None else 0.0;s1=tm[nb][0] if nb is not None else dur
            ga=pa if pa is not None else -1;gb=nb if nb is not None else len(sw)
            st=s0+(s1-s0)*(i-ga-0.5)/(gb-ga);tm[i]=(st,st+min(0.35,(s1-s0)/(gb-ga)))
    return list(zip(sw,tm))
