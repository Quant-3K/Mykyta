"""Public finite planning extension. MFSR-5 §§4–7 and MFSR-12 §5."""
from functools import lru_cache
from . import causal

DEPTH = 3


@lru_cache(maxsize=4096)
def search(roles, health, rates, cash, feedback, depth=DEPTH):
    """Expected total cost summed over roles, scaled by 1000**depth.

    health = ticks until first leak (1 means now). A reset protects the
    targeted role for the remaining horizon. No repeat target in this tree.
    """
    ticks = causal.H - DEPTH + depth
    scale = 1000**depth
    baseline = sum(2*max(0,ticks-h+1) for h in health)*scale
    if not depth or cash < 4 or min(health) > ticks-2:
        return baseline, None, baseline
    # Free observation before deciding. Delay wins ties.
    def continuation(target, success):
        groups = {}
        cost = 0
        for k,h,q in zip(roles,health,rates):
            restored = success and k == target
            leak = h <= 1 and not restored
            cost += 2*leak*(scale//1000)
            groups.setdefault(leak,[]).append(
                (k, causal.H+1 if restored else max(1,h-1), 0 if k==target else q))
        for group in groups.values():
            keys,lives,probs = zip(*group)
            cost += search(keys,lives,probs,cash-3-4*int(target is not None),
                           True,depth-1)[0]
        return cost

    next_health = tuple(max(1,h-1) for h in health)
    if feedback:
        delay = 1000*continuation(None,False)
    else:
        delay = (2*scale*sum(h==1 for h in health)
                 + 1000*search(roles,next_health,rates,cash-3,False,depth-1)[0])
    best, choice = delay, None
    for i,(k,h,q) in enumerate(zip(roles,health,rates)):
        if not q:
            continue
        if feedback:
            value = q*continuation(k,True) + (1000-q)*continuation(k,False)
        else:
            # Fixed sequence has additive benefits for distinct targets.
            remaining = rates[:i]+(0,)+rates[i+1:]
            value = (2*scale*sum(x==1 for x in health)
                     + 1000*search(roles,next_health,remaining,cash-7,False,depth-1)[0]
                     - 2*max(0,ticks-h+1)*q*(scale//1000))
        value += 4*len(roles)*scale
        if value < best:
            best, choice = value,k
    return best,choice,delay


def decide(p):
    plan = causal.plan(p)
    record = dict(mode=p["rule"], inherited=plan["choice"], trial=None,
                  fixed=None, benefit=0, information=0)
    if plan["choice"] is None:
        roles = tuple(plan["roles"])
        inputs = (roles,tuple(max(1,p["health"][k]) for k in roles),
                  tuple(plan["rates"][k] for k in roles),min(18,p["observation"]["stock"]))
        blind = search(*inputs,False)
        adaptive = search(*inputs,True)
        best,target,delay = adaptive if p["rule"]=="contingent" else blind
        unit = len(roles)*1000**(DEPTH-1)
        record.update(trial=target, fixed=blind[1], benefit=(delay-best)//unit,
                      information=(blind[0]-adaptive[0])//unit)
        if target:
            plan["choice"] = "service/"+target
    return causal.propose(p,plan),record


def propose(p):
    return decide(p)[0]
