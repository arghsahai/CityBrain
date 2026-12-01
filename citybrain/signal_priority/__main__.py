"""Build, validate and observe the isolated SUMO contract without interventions."""
import argparse
import json
from pathlib import Path
from .contract import build,validate,probe


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    network=build(args.output);contract=validate(network);observed=probe(network,contract)
    result=dict(contract=contract,probe=observed)
    (args.output/'contract-probe.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(observed,indent=2))


if __name__=='__main__':main()
