"""Export authored public reported quantity: no source retrieval or calculation."""
import argparse,json
from demo_palmer_quantity import WIRE
from quantity_discourse import decode_transcript
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("format",choices=("sx","json"));a=p.parse_args()
    print(WIRE if a.format=="sx" else json.dumps(decode_transcript(WIRE),ensure_ascii=True,indent=2))
if __name__=="__main__":main()
