"""Section 2 · autoscaling policies.  YOU EDIT THIS FILE (policy_queue).

A policy is called every DECIDE_EVERY seconds with an observation and a dict it may use
as memory. It returns the number of workers it wants (the controller clamps to [MIN, MAX]).

    Obs fields:
      t            seconds since start
      waiting      tasks in the queue, not started
      running      tasks being served right now
      ready        workers that finished cold start and take work
      starting     workers still in cold start (they cost money, serve nothing)
      cpu          mean CPU utilisation of ready workers, 0..1
      cold_s       cold start of one worker, seconds (from your Section 1 result)
      capacity     tasks/s one ready worker can serve
"""
from __future__ import annotations

import math
from dataclasses import dataclass

MIN_WORKERS, MAX_WORKERS = 1, 16
DECIDE_EVERY = 5


@dataclass
class Obs:
    t: float
    waiting: int
    running: int
    ready: int
    starting: int
    cpu: float
    cold_s: float
    capacity: float


def policy_cpu(obs: Obs, mem: dict) -> int:
    """Baseline, shaped like the Kubernetes HPA: desired = ceil(current * metric / target),
    tolerance 10 %, scale-down only after the recommendation has stayed lower for 30 s."""
    target, tol, window = 0.60, 0.10, 30
    current = obs.ready + obs.starting
    ratio = obs.cpu / target
    desired = current if abs(ratio - 1) <= tol else math.ceil(current * ratio)
    hist = mem.setdefault("recs", [])
    hist.append((obs.t, desired))
    mem["recs"] = hist = [(t, d) for t, d in hist if obs.t - t <= window]
    if desired < current:
        desired = max(d for _, d in hist)
    return desired


def policy_queue(obs: Obs, mem: dict) -> int:
    """TODO (section 2, stage 6): scale on the work that is waiting, not on CPU.

    Things a good answer thinks about (no formula given on purpose):
      * how much work one worker clears per decision interval
      * workers that are still starting will help soon, but not now
      * a burst that lasts less than one cold start
      * scaling down too eagerly, then paying the cold start again
    """
    current = obs.ready + obs.starting
    interval = DECIDE_EVERY

    # work expected to arrive while new workers are still cold
    warmup_horizon = max(interval, int(math.ceil(obs.cold_s)))
    recent = mem.setdefault("arrivals", [])
    recent.append((obs.t, obs.waiting + obs.running))
    recent[:] = [(t, q) for (t, q) in recent if obs.t - t <= max(30, warmup_horizon)]

    if len(recent) >= 2:
        dt = max(1.0, recent[-1][0] - recent[0][0])
        dqueue = recent[-1][1] - recent[0][1]
        backlog_growth = max(0.0, dqueue / dt)
    else:
        backlog_growth = 0.0

    # clear backlog within one cold-start window, plus absorb predicted growth.
    demand = obs.waiting + backlog_growth * warmup_horizon
    per_worker_window = max(1e-6, obs.capacity * interval)
    need_for_queue = int(math.ceil(demand / per_worker_window))

    # keep enough workers for current running tasks too.
    need_for_running = int(math.ceil(obs.running / max(1e-6, obs.capacity)))
    target = max(MIN_WORKERS, need_for_queue, need_for_running)

    # starting workers are already paid and coming soon.
    desired = max(target, current)

    # conservative downscale: only when queue has stayed empty for a while.
    quiet = mem.get("quiet", 0)
    quiet = quiet + interval if obs.waiting == 0 and obs.running <= obs.ready else 0
    mem["quiet"] = quiet
    if quiet >= max(30, int(math.ceil(obs.cold_s))) and obs.starting == 0:
        desired = max(MIN_WORKERS, min(desired, obs.ready - 1))

    return desired


POLICIES = {"cpu": policy_cpu, "queue": policy_queue}
