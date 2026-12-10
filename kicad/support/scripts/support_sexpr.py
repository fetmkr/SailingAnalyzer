"""Small lossless atom/string-aware KiCad S-expression helpers (stdlib only)."""
import json,re
class Atom(str): pass
def parse(text):
    stack=[]; root=None
    for t in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',text):
        if t=='(':
            v=[]
            if stack:stack[-1].append(v)
            else:root=v
            stack.append(v)
        elif t==')':stack.pop()
        else:stack[-1].append(json.loads(t) if t.startswith('"') else Atom(t))
    assert not stack
    return root
def dump(v):
    if isinstance(v,list):return '('+' '.join(dump(x) for x in v)+')'
    return str(v) if isinstance(v,Atom) else json.dumps(str(v),ensure_ascii=False)
def children(v,k):return [x for x in v if isinstance(x,list) and x and x[0]==k]
def child(v,k):return next((x for x in children(v,k)),None)
def walk(v,k):
    for x in v:
        if isinstance(x,list):
            if x and x[0]==k:yield x
            yield from walk(x,k)
def setprop(v,key,value):
    p=next((x for x in children(v,'property') if x[1]==key),None)
    if p:p[2]=value
    else:v.append([Atom('property'),key,value,[Atom('at'),Atom('0'),Atom('0'),Atom('0')],[Atom('effects'),[Atom('font'),[Atom('size'),Atom('1.27'),Atom('1.27')]],Atom('hide')]])
def getprop(v,key,default=''):
    return next((x[2] for x in children(v,'property') if x[1]==key),default)
