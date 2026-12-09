"""Hardware-independent interaction policy. All timestamps are monotonic seconds."""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class BlinkConfig:
    close_ratio: float = .22
    open_ratio: float = .26
    min_closed_s: float = .08
    max_closed_s: float = .65
    rearm_s: float = .06
    cooldown_s: float = .45
    max_gap_s: float = .20

    def __post_init__(self):
        if not all(math.isfinite(v) and v > 0 for v in vars(self).values()):
            raise ValueError("Positive finite thresholds required")
        if self.close_ratio >= self.open_ratio or self.min_closed_s >= self.max_closed_s:
            raise ValueError("Invalid hysteresis or wink duration")


class WinkDetector:
    """Emit one click after a completed unilateral wink, never on closure.

    A bilateral closure, missing frame, pause, or tracking gap cancels a
    pending gesture. Both eyes must be observed open before rearming.
    """
    def __init__(self, config=None):
        self.cfg = config or BlinkConfig()
        self.last_click = -math.inf
        self.reset()

    def reset(self):
        self.last_t = None
        self.open_since = None
        self.armed = False
        self.candidate = None
        self.closed_since = None
        self.closed = [False, False]

    def update(self, t, left, right, enabled=True, swapped=False):
        if not enabled or not all(isinstance(v,(int,float)) and math.isfinite(v) for v in (t,left,right)) or min(left,right)<0:
            self.reset()
            return None
        if self.last_t is not None and (t <= self.last_t or t-self.last_t > self.cfg.max_gap_s):
            self.reset()
        self.last_t = t
        for i,v in enumerate((left,right)):
            if v <= self.cfg.close_ratio:
                self.closed[i] = True
            elif v >= self.cfg.open_ratio:
                self.closed[i] = False
        # An ambiguous initial ratio cannot count as an observed open eye.
        both_open = left >= self.cfg.open_ratio and right >= self.cfg.open_ratio
        if all(self.closed):
            self.armed = False
            self.candidate = None
            self.open_since = None
            return None
        if self.candidate is not None:
            i = self.candidate
            opposite = 1-i
            ratios = (left,right)
            if self.closed[opposite] or ratios[opposite] < self.cfg.open_ratio or t-self.closed_since > self.cfg.max_closed_s:
                self.candidate = None
                self.armed = False
                self.open_since = None
                return None
            if both_open:
                duration = t-self.closed_since
                self.candidate = None
                self.armed = False
                self.open_since = t
                if duration >= self.cfg.min_closed_s and t-self.last_click >= self.cfg.cooldown_s:
                    self.last_click = t
                    return ("left","right")[i ^ int(swapped)]
            return None
        if both_open:
            if self.open_since is None:
                self.open_since = t
            if t-self.open_since >= self.cfg.rearm_s:
                self.armed = True
        else:
            self.open_since = None
            if self.armed and sum(self.closed)==1:
                i = self.closed.index(True)
                if (left,right)[1-i] >= self.cfg.open_ratio:
                    self.candidate = i
                    self.closed_since = t
            self.armed = False
        return None


class CursorFilter:
    """Time-based EMA; deadband relative to last emitted position, not last sample."""
    def __init__(self, tau_s=.06, deadband_px=3., max_gap_s=.20):
        if not all(math.isfinite(v) and v>0 for v in (tau_s,deadband_px,max_gap_s)):
            raise ValueError("Positive finite filter parameters required")
        self.tau_s,self.deadband_px,self.max_gap_s=tau_s,deadband_px,max_gap_s
        self.reset()

    def reset(self):
        self.last_t=None
        self.filtered=None
        self.emitted=None

    def update(self,t,target,actual,enabled=True):
        if not enabled or target is None or not all(math.isfinite(v) for v in (t,*target,*actual)):
            self.reset()
            return None
        if self.last_t is None or not 0<t-self.last_t<=self.max_gap_s:
            self.filtered=tuple(map(float,actual))
            self.emitted=tuple(map(int,actual))
            self.last_t=t
            return None
        alpha=-math.expm1(-(t-self.last_t)/self.tau_s)
        self.last_t=t
        self.filtered=tuple(a+alpha*(b-a) for a,b in zip(self.filtered,target))
        rounded=tuple(round(v) for v in self.filtered)
        if math.dist(rounded,self.emitted)>=self.deadband_px:
            self.emitted=rounded
            return rounded
        return None


def calibration_mapping(samples,target,config=None):
    """Return swapped mapping only with clear unilateral closure evidence."""
    if target not in ("left","right"):
        raise ValueError("Unknown calibration target")
    cfg=config or BlinkConfig()
    left=right=0
    for l,r in samples:
        if not all(math.isfinite(v) and v>=0 for v in (l,r)):
            continue
        left+=l<=cfg.close_ratio and r>=cfg.open_ratio
        right+=r<=cfg.close_ratio and l>=cfg.open_ratio
    if max(left,right)<3 or max(left,right)<3*min(left,right):
        return None
    detected="left" if left>right else "right"
    return detected!=target
