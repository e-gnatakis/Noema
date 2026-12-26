"""Local exact-byte shortest verified report carrier CLI; no implicit network or writes."""
import argparse
import sys
import carrier_selector as p
class Parser(argparse.ArgumentParser):
    def error(self,message):raise p.SelectorError('INVALID_CANDIDATE')
def bounded(stream,limit,code):
    try:raw=stream.read(limit+1)
    except OSError:raise p.SelectorError(code)from None
    p.require(len(raw)<=limit,code);return raw
def file_bytes(path,limit,code):
    p.require(path is not None,code)
    try:
        with open(path,'rb')as f:return bounded(f,limit,code)
    except (OSError,ValueError,TypeError):
        raise p.SelectorError(code)from None
def native_file(path,limit):
    code='INVALID_CANDIDATE';raw=file_bytes(path,limit+1,code)
    if raw.endswith(b'\n'):raw=raw[:-1]
    p.require(len(raw)<=limit,code)
    try:return raw.decode('utf-8')
    except UnicodeError:raise p.SelectorError(code)from None
def inputs(args):
    m=file_bytes(args.manifest_file,p.contract.MAX_JSON,'INVALID_CANDIDATE')
    prior=native_file(args.prior_file,p.contract.row.MAX_TRANSCRIPT)
    schema=native_file(args.schema_file,p.contract.row.MAX_SCHEMA_BYTES)
    wire=native_file(args.row_file,p.contract.row.MAX_BUNDLE_BYTES)
    named=file_bytes(args.bound_json_file,p.contract.MAX_JSON,'INVALID_CANDIDATE')
    return m,prior,schema,wire,named
def recipient(args):
    cap=file_bytes(args.capabilities_file,p.MAX_CAPABILITIES,'BAD_CAPABILITIES');parsed,pin=p._capabilities(cap);cache={}
    for item in args.cache:
        k,sep,path=item.partition('=')
        p.require(bool(sep and path)and k in p.CONTEXT_LIMITS and k not in cache,'BAD_CACHE')
        cache[k]=file_bytes(path,p.CONTEXT_LIMITS[k],'BAD_CACHE')
    p._cache(parsed,cache)
    return cap,cache
def main(argv=None):
    parser=Parser(description=__doc__);parser.add_argument('command',choices=('select','receive'));parser.add_argument('--capabilities-file',required=True);parser.add_argument('--cache',action='append',default=[])
    for flag in ('manifest','prior','schema','row','bound-json'):parser.add_argument('--'+flag+'-file')
    parser.add_argument('--emit-package',action='store_true')
    try:
        a=parser.parse_args(argv)
        if a.command=='select':
            source=inputs(a);verified=p._validated_candidates(*source);cap,cache=recipient(a)
            result,package=p._select_verified(*verified,cap,cache)
            out=package if a.emit_package else p.canonical(result)+b'\n'
        else:
            p.require(not a.emit_package and all(getattr(a,k)is None for k in ('manifest_file','prior_file','schema_file','row_file','bound_json_file')),'BAD_DELIVERY')
            cap,cache=recipient(a);delivery=bounded(sys.stdin.buffer,p.MAX_PACKAGE,'BAD_DELIVERY')
            result,_=p.receive(delivery,cap,cache);out=p.canonical(result)+b'\n'
        sys.stdout.buffer.write(out);return 0
    except p.SelectorError as e:
        print(e.code,file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
