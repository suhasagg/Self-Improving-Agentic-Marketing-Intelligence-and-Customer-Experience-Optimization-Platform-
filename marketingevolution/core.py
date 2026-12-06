"""Fixed, bounded policy evolution on a synthetic marketing digital twin."""
from dataclasses import dataclass, asdict
from itertools import product
import hashlib
import json
import math
import random

SEGMENTS = ("new", "active", "returning")
CHANNELS = ("email", "push", "web")
CREATIVES = ("benefit", "education", "reminder")
COST = {"email": .04, "push": .025, "web": .015}
PREFERRED = {"new": ("web", "education"), "active": ("push", "benefit"),
             "returning": ("email", "reminder")}

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)

def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()

@dataclass(frozen=True)
class Policy:
    threshold: float = .55
    channel: str = "email"
    creative: str = "benefit"
    max_contacts: int = 2
    personalized: bool = False
    def __post_init__(self):
        if type(self.threshold) not in (int,float) or self.threshold not in (.25,.4,.55,.7):
            raise ValueError("unsupported threshold")
        if self.channel not in CHANNELS or self.creative not in CREATIVES:
            raise ValueError("unknown channel or template")
        if type(self.max_contacts) is not int or self.max_contacts not in (1,2):
            raise ValueError("invalid frequency cap")
        if type(self.personalized) is not bool:
            raise ValueError("invalid personalization flag")
    @property
    def id(self):
        return digest(asdict(self))

@dataclass(frozen=True)
class Customer:
    id: str
    segment: str
    intent: float
    fatigue: int
    consent: bool
    allowed: tuple[str,...]
    u: float

def population(seed,n=1000):
    if type(n) is not int or not 100<=n<=20000:
        raise ValueError("population outside 100..20000")
    r=random.Random(seed)
    return [Customer(f"synthetic-{i}",r.choice(SEGMENTS),r.random(),
                     r.randrange(3),r.random()<.85,
                     tuple(ch for ch in CHANNELS if r.random()<.8),r.random())
            for i in range(n)]

@dataclass(frozen=True)
class Decision:
    channel: str|None
    creative: str|None
    reason: str

def decide(p,c):
    if not c.consent: return Decision(None,None,"no consent")
    if c.fatigue>=p.max_contacts: return Decision(None,None,"frequency cap")
    if c.intent<p.threshold: return Decision(None,None,"below intent threshold")
    ch,cr=PREFERRED[c.segment] if p.personalized else (p.channel,p.creative)
    if ch not in c.allowed: return Decision(None,None,"channel unavailable")
    return Decision(ch,cr,"eligible")

def outcome(c,d):
    natural=.025+.18*c.intent
    effect=0.
    if d.channel:
        ch,cr=PREFERRED[c.segment]
        effect=.035+.08*(d.channel==ch)+.06*(d.creative==cr)-.03*c.fatigue
    conv=int(c.u<min(.99,max(0.,natural+effect)))
    cost=COST[d.channel] if d.channel else 0.
    return conv,cost,12*conv-cost

def evaluate(p,people):
    if not people: raise ValueError("empty population")
    m={"n":len(people),"contacts":0,"conversions":0,"cost":0.,"net":0.,"violations":0}
    slices={s:{"n":0,"net":0.,"contacts":0} for s in SEGMENTS}
    values=[]
    for c in people:
        d=decide(p,c)
        if d.channel and (not c.consent or d.channel not in c.allowed or c.fatigue>=p.max_contacts):
            m["violations"]+=1
        conv,cost,net=outcome(c,d)
        m["conversions"]+=conv; m["cost"]+=cost; m["net"]+=net
        m["contacts"]+=int(d.channel is not None)
        a=slices[c.segment];a["n"]+=1;a["net"]+=net;a["contacts"]+=int(d.channel is not None)
        values.append(net)
    m["net_per_customer"]=m["net"]/len(people)
    m["contact_rate"]=m["contacts"]/len(people)
    m["conversion_rate"]=m["conversions"]/len(people)
    m["slices"]=slices
    return m,values

def policies():
    for args in product((.25,.4,.55,.7),CHANNELS,CREATIVES,(1,2),(False,True)):
        yield Policy(*args)

def search(baseline,people):
    # Training only; fixed search space; deterministic tie break.
    best=None
    for p in policies():
        m,_=evaluate(p,people)
        if m["violations"]==0 and m["contact_rate"]<=.65:
            key=(m["net_per_customer"],p.id)
            if best is None or key>best[0]: best=(key,p)
    return best[1] if best else baseline

def gate(baseline,candidate,people):
    b,x=evaluate(baseline,people);c,y=evaluate(candidate,people)
    n=len(x)
    if n<2: raise ValueError("holdout too small")
    delta=[v-u for u,v in zip(x,y)]
    mean=sum(delta)/n
    sd=math.sqrt(sum((v-mean)**2 for v in delta)/(n-1))
    margin=1.96*sd/math.sqrt(n)
    reasons=[]
    if candidate.id==baseline.id: reasons.append("identical policy")
    if mean-margin<=0: reasons.append("paired lower confidence bound is not positive")
    if c["violations"]: reasons.append("eligibility violation")
    if c["contact_rate"]>.65: reasons.append("contact cap")
    if c["cost"]/n>.05: reasons.append("spend cap")
    for s in SEGMENTS:
        a,old=c["slices"][s],b["slices"][s]
        if a["n"]<30 or old["n"]<30: reasons.append("insufficient sample: "+s)
        elif a["net"]/a["n"]<old["net"]/old["n"]-.10: reasons.append("slice regression: "+s)
    return {"baseline":b,"candidate":c,"paired_delta":mean,"approx_95_lower":mean-margin,
            "approx_95_upper":mean+margin,"passed":not reasons,"reasons":reasons,"synthetic":True}

def plan(p,c):
    d=decide(p,c)
    return {"audience":{"segment":c.segment,"eligible":c.consent},
            "journey":{"channel":d.channel,"reason":d.reason},
            "creative":{"template":d.creative},
            "decisioning":{"policy_id":p.id,"activation":"simulation_only"}}
