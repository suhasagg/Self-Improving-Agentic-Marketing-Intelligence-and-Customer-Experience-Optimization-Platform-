import json,time
from marketingevolution.core import Policy,population,search,gate
start=time.perf_counter()
p=search(Policy(),population(110,1000))
elapsed=time.perf_counter()-start
print(json.dumps({"search_seconds":elapsed,"candidate":p.id,"holdout":gate(Policy(),p,population(220,1000))},indent=2))
