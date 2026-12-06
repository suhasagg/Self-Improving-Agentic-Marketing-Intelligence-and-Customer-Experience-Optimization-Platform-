"""Measured synthetic load benchmark; explicit cap and no fabricated results."""
import argparse,json,time,statistics,tracemalloc
from concurrent.futures import ThreadPoolExecutor
from marketingevolution.core import Policy,population,evaluate
def main():
    p=argparse.ArgumentParser();p.add_argument("--n",type=int,default=5000)
    p.add_argument("--requests",type=int,default=20);p.add_argument("--workers",type=int,default=4);a=p.parse_args()
    if not 100<=a.n<=20000 or not 1<=a.requests<=200 or not 1<=a.workers<=16:p.error("workload limits")
    people=population(42,a.n);policy=Policy()
    def job(_):
        start=time.perf_counter();evaluate(policy,people);return (time.perf_counter()-start)*1000
    tracemalloc.start();start=time.perf_counter()
    with ThreadPoolExecutor(max_workers=a.workers) as ex: times=sorted(ex.map(job,range(a.requests)))
    elapsed=time.perf_counter()-start;_,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    pct=lambda p:times[min(len(times)-1,max(0,__import__("math").ceil(len(times)*p)-1))]
    print(json.dumps({"synthetic":True,"requests":a.requests,"customers_per_request":a.n,
        "workers":a.workers,"elapsed_s":elapsed,"requests_per_s":a.requests/elapsed,
        "p50_ms":pct(.5),"p95_ms":pct(.95),"p99_ms":pct(.99),"peak_python_bytes":peak},indent=2))
if __name__=="__main__":main()
