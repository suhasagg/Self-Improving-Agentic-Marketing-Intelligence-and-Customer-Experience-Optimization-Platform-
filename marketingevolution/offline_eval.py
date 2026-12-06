"""Evaluate externally supplied, consent-reviewed aggregate outcomes, never individual profiles."""
import argparse,csv,json,math
from .journey import randomized_trial
def evaluate_csv(path):
    # Exact aggregate schema; reject IDs, contact details, and extra columns.
    fields=["arm","n","conversions"]
    data={}
    with open(path,encoding="utf-8",newline="") as src:
        reader=csv.DictReader(src)
        if reader.fieldnames!=fields:raise ValueError("expected arm,n,conversions only")
        for row in reader:
            if row.get(None) or row["arm"] not in ("control","treatment") or row["arm"] in data:
                raise ValueError("expected exactly one row per arm")
            data[row["arm"]]=(int(row["n"]),int(row["conversions"]))
    if set(data)!={"control","treatment"}:raise ValueError("missing arm")
    result=randomized_trial(*data["control"],*data["treatment"])
    a,b=data["control"][0],data["treatment"][0]
    # Equal allocation assumption, asymptotic two-sided normal test.
    z=abs(a-b)/math.sqrt(a+b)
    result["equal_allocation_srm_p"]=math.erfc(z/math.sqrt(2))
    result["real_data_verified"]=False
    result["note"]="External aggregate counts; authorization, random assignment and allocation ratio not verified."
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument("csv");p.add_argument("--confirm-authorized-aggregates",action="store_true");a=p.parse_args()
    if not a.confirm_authorized_aggregates:p.error("confirm authorized aggregate dataset")
    print(json.dumps(evaluate_csv(a.csv),indent=2,allow_nan=False))
if __name__=="__main__":main()
