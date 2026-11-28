"""Attempt-level API accounting. The evaluator has a separate, reported phase."""
import time
from datetime import datetime, timezone
from dataclasses import dataclass, field
from .common import digest


def utc_now():
    return datetime.now(timezone.utc).isoformat()


@dataclass
class ToolLedger:
    max_online_calls: int = 10000
    attempts: list = field(default_factory=list)
    progress: object = None

    def emit(self):
        if self.progress:
            self.progress({'tool_calls': self.attempts, 'tool_ledger': self.summary()})

    def call(self, action, function, phase='online', label='api'):
        if phase not in {'online', 'evaluation'}:
            raise ValueError('Unknown tool phase')
        if phase == 'online' and self.online_calls >= self.max_online_calls:
            raise RuntimeError('tool_call_budget_exhausted')
        record = {'action': action, 'action_hash': digest(action), 'phase': phase,
                  'label': label, 'status': 'started', 'started_utc': utc_now()}
        self.attempts.append(record)
        self.emit()
        started = time.perf_counter()
        try:
            output = function()
            output_hash = digest(output)
        except BaseException as exc:
            record.update(status='failed', error={'type':type(exc).__name__, 'message':str(exc)})
            raise
        else:
            record.update(status='completed', output=output, output_hash=output_hash)
            return output
        finally:
            record.update(finished_utc=utc_now(), seconds=time.perf_counter()-started)
            self.emit()

    @property
    def online_calls(self):
        return sum(a['phase'] == 'online' for a in self.attempts)

    def summary(self):
        return {'online_calls':self.online_calls,
                'evaluation_calls':sum(a['phase']=='evaluation' for a in self.attempts),
                'attempted_calls':len(self.attempts),
                'failed_calls':sum(a['status']=='failed' for a in self.attempts),
                'started_but_unfinished':sum(a['status']=='started' for a in self.attempts),
                'seconds':sum(a.get('seconds',0) for a in self.attempts),
                'limit_online_calls':self.max_online_calls}
