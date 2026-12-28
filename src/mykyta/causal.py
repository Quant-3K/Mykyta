"""Stage 6 public policy. MFSR-4 §§8–11, MFSR-5, MFSR-12."""
from . import individuate

H = 8
PORTS = "XYZ"


def empty():
    return dict(counts={k: [0, 0] for k in PORTS}, pending=None, last=None,
                scored=0, squared=0, misses=0, censored=0)


def plan(p):
    """Milliunits. One optional repair, stable role, no future income credit."""
    v, h = p["observation"], p["health"]
    roles = p["experience"]["candidates"]
    rates = {k: (a+2)*1000//(a+b+3) for k,(a,b) in p["self_model"]["counts"].items()}
    price = 1+p["fee"]
    # Sum over equiprobable roles, retaining ties in favour of no action.
    def best(group, delay):
        ticks = {k: max(0, H-max(delay, h[k]-1)) for k in group}
        cost = 2000*sum(ticks.values())
        value, target = cost, None
        for k in group:
            trial = cost + 4000*len(group) - 2*ticks[k]*rates[k]
            if trial < value:
                value, target = trial, k
        return value, target

    def delayed(port):
        groups = {}
        total = 0
        for k in roles:
            leak = h[k] <= 1
            total += 2000*leak
            groups.setdefault((leak, leak or k == port), []).append(k)
        return total + sum(best(g, 1)[0] for g in groups.values())

    now, target = best(roles, 0)
    free = delayed(None)
    reference = min(now, free)
    gain = {k: (reference-delayed(k))//len(roles) for k in roles}
    probe = max(roles, key=gain.get)
    choice = None
    if gain[probe] > 1000*price and v["stock"] >= price+5:
        choice = "inspect/"+probe
    elif now <= free and target and v["stock"] >= 4:
        choice = "service/"+target
    # Forecast leakage under ordinary service and each auxiliary intervention.
    ordinary = 1000*sum(h[k] <= 1 for k in roles)
    predictions = {"service": ordinary//len(roles)}
    for k in PORTS:
        saved = rates[k] if k in roles and h[k] <= 1 else 0
        predictions["service/"+k] = (ordinary-saved)//len(roles)
    return dict(cut=v["cut"], roles=roles.copy(), rates=rates, price=price,
                gain=gain, choice=choice, forecasts=predictions)


def propose(p, decision=None):
    action = (decision or plan(p))["choice"]
    if not action:
        return individuate.propose(p)
    return {k:p["observation"][k] for k in ("run","cut","job")} | dict(action=action)


def observe(mem, cut, health, leak):
    f = mem["pending"]
    if f is None or f["cut"] != cut-1:
        raise ValueError("Missing or stale intervention")
    mem["pending"] = None
    prob = f["forecasts"].get(f["action"], f["forecasts"]["service"])
    mem["scored"] += 1
    mem["squared"] += (prob-1000*leak)**2
    mem["misses"] += int((prob >= 500) != leak)
    effect = None
    if f["action"].startswith("service/") and f["prior"] < 48:
        k = f["action"][-1]
        if health[k] not in (47, max(0,f["prior"]-1)):
            raise ValueError("Unmodelled actuator response")
        effect = health[k] == 47
        mem["counts"][k][int(not effect)] += 1
    mem["last"] = dict(cut=f["cut"], action=f["action"], probability=prob,
                       observed=leak, reset=effect)
