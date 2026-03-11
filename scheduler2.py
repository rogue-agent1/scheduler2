#!/usr/bin/env python3
"""scheduler2 — Process scheduler simulation (FIFO, SJF, Round Robin, Priority). Zero deps."""
from collections import deque

class Process:
    def __init__(self, pid, burst, arrival=0, priority=0):
        self.pid, self.burst, self.arrival, self.priority = pid, burst, arrival, priority
        self.remaining = burst
        self.start = self.finish = -1
    @property
    def turnaround(self): return self.finish - self.arrival if self.finish >= 0 else 0
    @property
    def waiting(self): return self.turnaround - self.burst

def fifo(processes):
    procs = sorted(processes, key=lambda p: p.arrival)
    t = 0
    for p in procs:
        t = max(t, p.arrival)
        p.start = t; t += p.burst; p.finish = t
    return procs

def sjf(processes):
    procs = [Process(p.pid, p.burst, p.arrival, p.priority) for p in processes]
    done, t, results = set(), 0, []
    while len(done) < len(procs):
        ready = [p for p in procs if p.arrival <= t and p.pid not in done]
        if not ready:
            t = min(p.arrival for p in procs if p.pid not in done)
            continue
        p = min(ready, key=lambda p: p.burst)
        p.start = t; t += p.burst; p.finish = t
        done.add(p.pid); results.append(p)
    return results

def round_robin(processes, quantum=2):
    procs = [Process(p.pid, p.burst, p.arrival) for p in processes]
    queue = deque()
    t, idx = 0, 0
    procs_sorted = sorted(procs, key=lambda p: p.arrival)
    remaining = {p.pid: p.burst for p in procs}
    starts = {}
    while remaining:
        while idx < len(procs_sorted) and procs_sorted[idx].arrival <= t:
            queue.append(procs_sorted[idx]); idx += 1
        if not queue:
            if idx < len(procs_sorted):
                t = procs_sorted[idx].arrival; continue
            break
        p = queue.popleft()
        if p.pid not in starts: starts[p.pid] = t
        run = min(quantum, remaining[p.pid])
        t += run; remaining[p.pid] -= run
        while idx < len(procs_sorted) and procs_sorted[idx].arrival <= t:
            queue.append(procs_sorted[idx]); idx += 1
        if remaining[p.pid] > 0:
            queue.append(p)
        else:
            p.start = starts[p.pid]; p.finish = t; del remaining[p.pid]
    return procs

def show(name, procs):
    print(f"\n{name}:")
    print(f"  {'PID':>4} {'Burst':>6} {'Arrive':>7} {'Start':>6} {'Finish':>7} {'Wait':>5} {'Turn':>5}")
    for p in procs:
        if p.finish >= 0:
            print(f"  {p.pid:>4} {p.burst:>6} {p.arrival:>7} {p.start:>6} {p.finish:>7} {p.waiting:>5} {p.turnaround:>5}")
    done = [p for p in procs if p.finish >= 0]
    avg_w = sum(p.waiting for p in done) / len(done)
    avg_t = sum(p.turnaround for p in done) / len(done)
    print(f"  Avg wait: {avg_w:.1f}, Avg turnaround: {avg_t:.1f}")

def main():
    procs = [Process("P1",6,0), Process("P2",8,1), Process("P3",7,2), Process("P4",3,3)]
    show("FIFO", fifo(procs))
    show("SJF", sjf(procs))
    show("Round Robin (q=2)", round_robin(procs, 2))

if __name__ == "__main__":
    main()
