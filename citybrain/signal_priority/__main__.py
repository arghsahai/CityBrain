"""Observe a normal contract or explicitly run the isolated simulated-priority demo."""
import argparse
import json
from pathlib import Path
from .contract import build,validate,probe,safe_output


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--matched-demo',action='store_true')
    parser.add_argument('--enable-simulated-priority',action='store_true')
    parser.add_argument('--seed',type=int,default=17)
    parser.add_argument('--seconds-per-step',type=float,default=0)
    parser.add_argument('--scenario',choices=['matched','route-change','readback-failure'],default='matched',help='Owned synthetic diagnostic; fault cases are not valid performance comparisons')
    args=parser.parse_args()
    if args.matched_demo!=args.enable_simulated_priority:parser.error('Matched demo requires explicit --matched-demo and --enable-simulated-priority together')
    if args.scenario!='matched' and not args.matched_demo:parser.error('Diagnostic scenarios require both explicit simulation flags')
    if args.matched_demo:
        from .demo import matched_demo
        result=matched_demo(args.output,args.seed,args.seconds_per_step,scenario=args.scenario)
        print(json.dumps({k:result[k] for k in ('scenario','valid_comparison','travel_difference_seconds','warning')},indent=2))
        if not result['valid_comparison']:raise SystemExit(1)
        return
    args.output=safe_output(args.output)
    args.output.mkdir(parents=True,exist_ok=False)
    network=build(args.output);contract=validate(network);observed=probe(network,contract)
    result=dict(contract=contract,probe=observed)
    (args.output/'contract-probe.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(observed,indent=2))


if __name__=='__main__':main()
