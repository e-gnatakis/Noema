"""Explicit reusable typed row schemas with exact native claim-ledger expansion."""
import hashlib
import importlib.util
from pathlib import Path
import re
import sys

SCHEMA_PROFILE='NOEMA-ROW-SCHEMA/0.1'
PROFILE='NOEMA-ROW-BUNDLE/0.1'
HERE=Path(__file__).parent
ID=re.compile(r'[A-Za-z][A-Za-z0-9_-]{0,63}')
UINT=re.compile(r'0|[1-9][0-9]{0,8}')
SINT=re.compile(r'0|-?[1-9][0-9]{0,17}')
POS=re.compile(r'[1-9][0-9]{0,17}')


def _load(name,rel):
    s=importlib.util.spec_from_file_location(name,HERE.parent/rel)
    m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m);return m

p4=_load('_row_stance','discourse-04/stance_discourse.py')
p5=_load('_row_causal','discourse-05/causal_discourse.py')
SUPPORTED={p4.PROFILE:p4,p5.PROFILE:p5};lex=p4.lex
MAX_TRANSCRIPT=p4.MAX_TRANSCRIPT
MAX_SCHEMA_BYTES=65536
MAX_BUNDLE_BYTES=MAX_TRANSCRIPT+8192
ERRORS=(ValueError,TypeError,KeyError,AttributeError,UnicodeError,OverflowError,RecursionError)


def require(ok):
    if not ok:raise ValueError('invalid or incompatible row schema')


def _data(text,limit):
    require(type(text)is str and len(text)<=limit)
    try:raw=text.encode('utf-8')
    except UnicodeError:raise ValueError('invalid row schema encoding')from None
    require(len(raw)<=limit);return raw


def _sha(b):return hashlib.sha256(b).hexdigest()
def _id(x):return type(x)is str and ID.fullmatch(x)is not None


def _prior(raw):
    data=_data(raw,MAX_TRANSCRIPT)
    try:
        h=lex.tree_of(raw.split('\n',1)[0]);require(len(h)>=2 and h[0]=='hello'and type(h[1])is str and h[1]in SUPPORTED)
        codec=SUPPORTED[h[1]];base=codec.decode_transcript(raw)
        return raw,data,codec,base,_sha(data)
    except ERRORS:raise ValueError('invalid row schema prior')from None


def _atom(x):
    require(type(x)is str);lex.decode(x);return x


def _slot(ref,typ,types):
    require(type(ref)is list and len(ref)==2 and ref[0]=='v'and type(ref[1])is str and POS.fullmatch(ref[1])is not None)
    n=int(ref[1]);require(1<=n<=256 and n<=len(types)+1)
    if n==len(types)+1:types.append(typ)
    else:require(types[n-1]==typ)


def _template_row(t,types):
    require(type(t)is list and t and type(t[0])is str);tag=t[0]
    if tag=='f':
        require(len(t)==4);_atom(t[1]);_slot(t[2],'atom',types);_slot(t[3],'pol',types)
    elif tag=='c':
        require(len(t)==5);_atom(t[1]);_slot(t[2],'uint',types);_slot(t[3],'uint',types);_atom(t[4])
    else:
        require(tag=='q'and len(t)in(7,11));_atom(t[1]);_slot(t[2],'atom',types);_slot(t[3],'sint',types);_slot(t[4],'pos',types);_atom(t[5]);u=t[6]
        if u in('n','u'):require(len(t)==7)
        else:
            require(u=='r'and len(t)==11)
            for i,typ in zip(range(7,11),('sint','pos','sint','pos')):_slot(t[i],typ,types)


def _schema(raw):
    data=_data(raw,MAX_SCHEMA_BYTES);lines=raw.split('\n');require(2<=len(lines)<=17 and all(lines))
    try:
        require(lex.tree_of(lines[0])==['rs',SCHEMA_PROFILE]);templates={};previous=None
        for line in lines[1:]:
            t=lex.tree_of(line);require(3<=len(t)<=130 and t[0]=='t'and _id(t[1]))
            key=t[1];require(previous is None or previous<key);previous=key;types=[]
            for stmt in t[2:]:_template_row(stmt,types)
            require(1<=len(types)<=256);templates[key]=(t[2:],types)
        return templates,_sha(data)
    except ERRORS:raise ValueError('invalid reusable row schema')from None


def _value(x,typ):
    require(type(x)is str)
    if typ=='atom':_atom(x)
    elif typ=='pol':require(x in ('+','-'))
    else:require({'uint':UINT,'sint':SINT,'pos':POS}[typ].fullmatch(x)is not None)


def _native(ctx,append):
    prior,data,codec,base,_=ctx;raw=_data(append,MAX_TRANSCRIPT);require(bool(raw)and len(data)+len(raw)+1<=MAX_TRANSCRIPT)
    try:
        d=codec.decode_transcript(prior+'\n'+append);n=len(base['records']);records=d['records'][n:]
        require(d['records'][:n]==base['records']and records and all(x['type']=='claim'and x['statement']['kind']in('fact','count','quantity')for x in records))
        rows=[lex.tree_of(line)for line in append.split('\n')];require(len(rows)==len(records));return rows
    except ERRORS:raise ValueError('invalid or unsupported native row append')from None


def _prefix(x):return _id(x)and len(x)<=63 and not x[-1].isdigit()


def _ids(prefix,start,count):
    require(_prefix(prefix)and type(start)is str and UINT.fullmatch(start)is not None)
    n=int(start);require(n+count-1<=999999999)
    ids=[prefix+str(n+i)for i in range(count)];require(all(map(_id,ids)));return ids


def _sequence(rows):
    first=rows[0][1];m=re.fullmatch(r'([A-Za-z][A-Za-z0-9_-]*?)([0-9]+)',first);require(m is not None)
    prefix,start=m.groups();require(_ids(prefix,start,len(rows))==[r[1]for r in rows]);return prefix,start


def _match(template,rows):
    stmts,types=template
    if len(stmts)!=len(rows):return None
    values=[None]*len(types)
    def bind(ref,token):
        idx=int(ref[1])-1
        if values[idx]is None:values[idx]=token;return True
        return values[idx]==token
    for t,row in zip(stmts,rows):
        s=row[7];tag=t[0]
        if tag=='f':
            if s[0]!='fact'or s[1]!=t[1]or not bind(t[2],s[2])or not bind(t[3],'+'if s[3]=='affirm'else'-'):return None
        elif tag=='c':
            if s[0]!='count'or s[1]!=t[1]or s[4]!=t[4]or not bind(t[2],s[2])or not bind(t[3],s[3]):return None
        else:
            if s[0]!='quantity'or s[1]!=t[1]or s[4]!=t[5]:return None
            u=s[5];code={'not-stated':'n','unknown':'u','containing-range':'r'}[u[1]]
            if t[6]!=code or not all(bind(ref,v)for ref,v in zip(t[2:5],(s[2],s[3][1],s[3][2]))):return None
            if code=='r'and not all(bind(ref,v)for ref,v in zip(t[7:],(*u[2][1:],*u[3][1:]))):return None
    require(all(v is not None for v in values));return values


def _groups(rows):
    groups=[]
    for r in rows:
        meta=r[2:7]+r[8][1:]
        if not groups or groups[-1][0]!=meta:groups.append((meta,[]))
        groups[-1][1].append(r)
    return groups


def _pack(ctx,schemas,append):
    templates,sh=schemas;rows=_native(ctx,append);out=[lex.sexp(['rb',PROFILE,ctx[4],sh])]
    for meta,group in _groups(rows):
        prefix,start=_sequence(group);matches=[]
        for name,template in templates.items():
            values=_match(template,group)
            if values is not None:matches.append((name,values))
        require(len(matches)==1);name,values=matches[0]
        frame=lex.sexp(['b',name,prefix,start,*meta[:5],['e',*meta[5:]],['v',*values]])
        lex.tree_of(frame);out.append(frame)
    require(2<=len(out)<=129);wire='\n'.join(out);_data(wire,MAX_BUNDLE_BYTES);return wire


def pack(prior,schema,append):
    """Use exactly one explicit template per maximal contiguous metadata group."""
    return _pack(_prior(prior),_schema(schema),append)


def _emit(t,values):
    def v(ref):return values[int(ref[1])-1]
    if t[0]=='f':return ['fact',t[1],v(t[2]),'affirm'if v(t[3])=='+'else'deny']
    if t[0]=='c':return ['count',t[1],v(t[2]),v(t[3]),t[4]]
    u=t[6]
    if u=='r':unc=['uncertainty','containing-range',['rational',v(t[7]),v(t[8])],['rational',v(t[9]),v(t[10])]]
    else:unc=['uncertainty','not-stated'if u=='n'else'unknown']
    return ['quantity',t[1],v(t[2]),['rational',v(t[3]),v(t[4])],t[5],unc]


def expand(prior,schema,wire):
    """Bind exact prior and schema; expand ordered typed slots and verify exact canonical repack."""
    ctx=_prior(prior);schemas=_schema(schema);templates,sh=schemas;_data(wire,MAX_BUNDLE_BYTES);lines=wire.split('\n');require(2<=len(lines)<=129 and all(lines))
    try:
        require(lex.tree_of(lines[0])==['rb',PROFILE,ctx[4],sh]);out=[];previous=None
        for line in lines[1:]:
            t=lex.tree_of(line);require(len(t)==11 and t[0]=='b'and all(type(x)is str for x in t[1:9])and t[1]in templates)
            stmts,types=templates[t[1]];ids=_ids(t[2],t[3],len(stmts));e,v=t[9:];require(type(e)is list and 2<=len(e)<=17 and e[0]=='e'and all(type(x)is str for x in e[1:]))
            require(type(v)is list and len(v)==len(types)+1 and v[0]=='v');values=v[1:]
            for x,typ in zip(values,types):_value(x,typ)
            metadata=t[4:9]+e[1:];require(previous!=metadata);previous=metadata
            for ident,stmt in zip(ids,stmts):out.append(lex.sexp(['claim',ident,*t[4:9],_emit(stmt,values),['evidence',*e[1:]]]))
        append='\n'.join(out);require(_pack(ctx,schemas,append)==wire);return append
    except ERRORS:raise ValueError('invalid or incompatible typed row bundle')from None
