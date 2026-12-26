"""Local versioned recorded CNF report contract CLI."""
import argparse
import json
import sys
import report_contract as p

class Parser(argparse.ArgumentParser):
    def error(self,message):raise ValueError('invalid report CLI arguments')
def read_limit(stream,limit):
    raw=stream.read(limit+1)
    if len(raw)>limit:raise ValueError('bounded read')
    return raw
def read_file(path,limit):
    with open(path,'rb')as f:return read_limit(f,limit)
def native_read(stream,limit):
    raw=stream.read(limit+2)
    if raw.endswith(b'\n'):raw=raw[:-1]
    if len(raw)>limit:raise ValueError('bounded native read')
    return raw.decode('utf-8')
def native_file(path,limit):
    with open(path,'rb')as f:return native_read(f,limit)
def main(argv=None):
    parser=Parser(description=__doc__);parser.add_argument('command',choices=('reports','answer','bound-json','native'));parser.add_argument('--manifest-file',required=True);parser.add_argument('--prior-file');parser.add_argument('--schema-file');parser.add_argument('--report',action='append',default=[])
    try:
        args=parser.parse_args(argv)
        manifest=read_file(args.manifest_file,p.MAX_JSON);m,_=p._manifest(manifest)
        paths={}
        allowed={c['claim_id']for c in m['cases']}
        for item in args.report:
            k,sep,path=item.partition('=')
            p.require(bool(sep and path)and k in allowed and k not in paths);paths[k]=path
        if args.command=='native':
            p.require(args.prior_file is not None and args.schema_file is not None)
            prior=native_file(args.prior_file,p.row.MAX_TRANSCRIPT)
            # Prior is validated before selected schema file and before stdin.
            p.row._prior(prior)
            schema=native_file(args.schema_file,p.row.MAX_SCHEMA_BYTES)
            p._prepare_native(m,prior,schema)
            result=p.validate_native(manifest,prior,schema,native_read(sys.stdin.buffer,p.row.MAX_BUNDLE_BYTES))
        else:
            p.require(args.prior_file is None and args.schema_file is None)
            raw=read_limit(sys.stdin.buffer,p.MAX_JSON)
            result={'reports':p.validate_reports,'answer':p.validate_answer,'bound-json':p.validate_bound_json}[args.command](manifest,raw)
        exit_code=0
        if paths:
            provided={}
            for k,path in paths.items():
                try:provided[k]=read_file(path,p.MAX_JSON)
                except (OSError,ValueError):continue
            comparison=p.compare_reports(manifest,result,provided)
            result={**result,'recorded_report_comparison':comparison}
            if comparison['overall']!='MATCH':exit_code=3
        sys.stdout.buffer.write(json.dumps(result,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':')).encode('utf-8')+b'\n')
        return exit_code
    except (OSError,ValueError,TypeError,UnicodeError,OverflowError,RecursionError,KeyError):
        print('Invalid or incompatible CNF report contract input',file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
