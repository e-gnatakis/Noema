"""Small synthetic held-out wire cases. No experimental outputs or private data."""
import json
from codec import encode,decode,encode_batch,decode_batch,canonical,BOOK_RAW,TARGET
def p(name,**r):return {"kind":"proposition","predicate":name,"roles":r}
def record(item,content,**extra):return {"type":"assertion","act_id":None,"speaker":"u","item":item,"author":"u","content":content,**extra}
def cases():
 yield "Participant u asserts item m: experiment alpha ran during winter.",[record("m",p("ran",experiment="alpha",run="winter"))]
 yield "Participant u asserts item k: pressure decreased during dawn. Participant u asserts item l: the magnitude of item k is 9 pascals.",[record("k",p("reduce",theme="pressure",scope="dawn")),record("l",p("magnitude",theme={"kind":"item_reference","id":"k"},value={"kind":"quantity","value":9,"unit":"pascals"}))]
 yield "Participant u asserts item w: an observation by u of an event described as temperature decreasing during spring was made during summer.",[record("w",{"kind":"observation_act_description","observer":"u","observed":{"kind":"event_description","satisfies":p("reduce",theme="temperature",scope="spring")},"scope":"summer"})]
 yield "Participant u asserts item n: an event described as current decreasing caused an alarm of type blue.",[record("n",{"kind":"causal_relation","cause":{"kind":"event_description","satisfies":p("reduce",theme="current")},"effect":{"kind":"event_description","satisfies":p("alarm",type="blue")}})]
 r=record("z",p("ran",experiment="lambda",run="night"));r.update(type="open_item",truth_alternatives=[True,False],preferred_alternative=None)
 yield "Participant u opens item z: whether experiment lambda ran during night is unresolved; both truth alternatives possible, no preferred alternative.",[r]
 yield "Participant u asserts item t: sensor decreased. This assertion record is explicitly incomplete.",[record("t",p("reduce",theme="sensor"),complete=False)]
def target(rows):return {"profile":TARGET,"participants":["u"],"records":rows}
def main():
 totals=[0,0,0,0]; targets=[]
 for i,(english,rows) in enumerate(cases(),1):
  x=target(rows);w=encode(x);assert decode(w)==x;targets.append(x)
  compact={"participants":x["participants"],"records":[{k:v for k,v in r.items() if k not in {"author","act_id"}} for r in rows]}
  # Stronger JSON semantic baseline includes explicit IDs/schema and all fields, no whitespace.
  sizes=[len(english.encode()),len(canonical(x)),len(canonical(compact)),len(w)];totals=[a+b for a,b in zip(totals,sizes)]
  print(i,*sizes)
 batch=encode_batch(targets);assert decode_batch(batch)==targets
 print("total English/minified target JSON/minified implied-field JSON/wire",*totals,"codebook bytes",len(BOOK_RAW),"wire plus codebook",totals[3]+len(BOOK_RAW),"batch wire",len(batch),"batch plus codebook",len(batch)+len(BOOK_RAW))
if __name__=="__main__":main()
