"""Lossless canonical claim-only append grouping over explicit native discourse metadata."""
import hashlib
import importlib.util
from pathlib import Path
import sys

PROFILE = 'NOEMA-CLAIM-GROUP/0.1'
HERE = Path(__file__).parent


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


p4 = _load('_group_stance', 'discourse-04/stance_discourse.py')
p5 = _load('_group_causal', 'discourse-05/causal_discourse.py')
SUPPORTED = {p4.PROFILE:p4, p5.PROFILE:p5}
lex = p4.lex
MAX_TRANSCRIPT = p4.MAX_TRANSCRIPT
MAX_GROUP_BYTES = MAX_TRANSCRIPT + 8192
MAX_GROUP_LINES = 257
ERRORS = (ValueError,TypeError,KeyError,AttributeError,UnicodeError,OverflowError,RecursionError)


def require(ok):
    if not ok:raise ValueError('invalid or incompatible claim group')


def _data(text, limit):
    require(type(text) is str and len(text)<=limit)
    try:
        raw=text.encode('utf-8')
    except UnicodeError:
        raise ValueError('invalid claim group encoding') from None
    require(len(raw)<=limit)
    return raw


def _prior(prior):
    raw=_data(prior,MAX_TRANSCRIPT)
    try:
        h=lex.tree_of(prior.split('\n',1)[0])
        require(len(h)>=2 and h[0]=='hello' and type(h[1])is str and h[1]in SUPPORTED)
        codec=SUPPORTED[h[1]];base=codec.decode_transcript(prior)
    except ERRORS:
        raise ValueError('invalid claim group prior') from None
    return prior,raw,codec,base,hashlib.sha256(raw).hexdigest()


def _native(ctx,append):
    prior,base_bytes,codec,base,_=ctx
    raw=_data(append,MAX_TRANSCRIPT);require(bool(raw)and len(base_bytes)+1+len(raw)<=MAX_TRANSCRIPT)
    try:
        full=codec.decode_transcript(prior+'\n'+append);n=len(base['records']);records=full['records'][n:]
        require(full['records'][:n]==base['records']and records and all(r['type']=='claim'and r['statement']['kind']in ('fact','count','quantity')for r in records))
        rows=[lex.tree_of(line)for line in append.split('\n')]
        require(len(rows)==len(records))
        return rows
    except ERRORS:
        raise ValueError('invalid or unsupported native claim append') from None


def _short(row):
    stmt=row[7];kind=stmt[0]
    if kind=='fact':return ['r',row[1],'f',stmt[1],stmt[2],'+'if stmt[3]=='affirm'else'-']
    if kind=='count':return ['r',row[1],'c',*stmt[1:]]
    require(kind=='quantity')
    u=stmt[5];tag={'not-stated':'n','unknown':'u','containing-range':'r'}[u[1]]
    compact=['r',row[1],'q',stmt[1],stmt[2],*stmt[3][1:],stmt[4],tag]
    if tag=='r':compact.extend([*u[2][1:],*u[3][1:]])
    return compact


def _pack_rows(ctx,rows):
    out=[lex.sexp(['cg',PROFILE,ctx[4]])];old=None
    for row in rows:
        metadata=row[2:7]+row[8][1:]
        if metadata!=old:
            out.append(lex.sexp(['g',*metadata]));old=metadata
        out.append(lex.sexp(_short(row)))
    require(3<=len(out)<=MAX_GROUP_LINES)
    wire='\n'.join(out);_data(wire,MAX_GROUP_BYTES);return wire


def pack(prior,append):
    """Produce canonical grouped rows; all original native fields retained."""
    ctx=_prior(prior)
    return _pack_rows(ctx,_native(ctx,append))


def _statement(row):
    require(len(row)>=3 and all(type(x)is str for x in row));tag=row[2]
    if tag=='f':
        require(len(row)==6 and row[5]in ('+','-'))
        return ['fact',row[3],row[4],'affirm'if row[5]=='+'else'deny']
    if tag=='c':
        require(len(row)==7);return ['count',*row[3:]]
    require(tag=='q'and len(row)in (9,13));kind=row[8]
    if kind in ('n','u'):
        require(len(row)==9);u=['uncertainty','not-stated'if kind=='n'else'unknown']
    else:
        require(kind=='r'and len(row)==13);u=['uncertainty','containing-range',['rational',row[9],row[10]],['rational',row[11],row[12]]]
    return ['quantity',row[3],row[4],['rational',row[5],row[6]],row[7],u]


def expand(prior,wire):
    """Validate compact framing, expand exact native append, repack to verify canonical grouping."""
    ctx=_prior(prior);_data(wire,MAX_GROUP_BYTES)
    lines=wire.split('\n');require(3<=len(lines)<=MAX_GROUP_LINES and all(lines))
    try:
        require(lex.tree_of(lines[0])==['cg',PROFILE,ctx[4]])
        old=None;group=None;used=False;out=[]
        for line in lines[1:]:
            row=lex.tree_of(line);require(bool(row))
            if row[0]=='g':
                require(group is None or used)
                require(7<=len(row)<=22 and all(type(v)is str for v in row));group=row[1:]
                require(group!=old);old=group;used=False
            else:
                require(row[0]=='r'and group is not None)
                statement=_statement(row)
                out.append(lex.sexp(['claim',row[1],*group[:5],statement,['evidence',*group[5:]]]))
                used=True
        require(group is not None and used)
        append='\n'.join(out);rows=_native(ctx,append)
        require(_pack_rows(ctx,rows)==wire)
        return append
    except ERRORS:
        raise ValueError('invalid or incompatible claim group wire') from None
