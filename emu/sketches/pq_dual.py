# The RP2350's second core, for the post-quantum bench: a job of numbered items that both cores
# take from, in order. The other core works through it on its own, so it keeps hashing while the
# first draws the screen or waits for the bench's next tick. pq_sig.py makes WOTS keys, FORS
# subtrees and runs of a search this way, with the "c" engine.
#
#   job = share(fn, start, end, ahead)   items start..end-1; fn(i, w) does item i on core w
#   job.ready(i)    on the first core: True once item i is done; if not, it does a free item itself
#   job.out(i)      what fn returned for item i, which frees its place for another
#   close()         end the job: the other core finishes the item it is on, and waits for the next
#   did             items done by each core, [first, other], since it started
#
# The first core uses the items in order. The other runs at most `ahead` items past the last one
# used: each result waits in one of `ahead` places. fn(i, w) keeps any scratch space of its own
# apart by w, 0 for the first core and 1 for the other.
#
# MicroPython on the RP2350 has no global lock, so the two cores really run at once; timers and
# other scheduled work stay on the first core. A lock guards the next item to take. A result is
# stored before its item's number, so the first core never takes one that is not there yet.
# MicroPython's locks are plain mutexes, which either core may release. Without _thread (the
# emulator), or if the thread will not start, ok is False and nothing uses it.
import sys
import time
from array import array

try:
    import _thread
except ImportError:
    _thread = None
try:
    _nap = time.sleep_us                # MicroPython
except AttributeError:
    def _nap(us):                       # CPython, for host_test.py
        time.sleep(us / 1e6)

ok = False
did = array("i", [0, 0])
_job = None
_take = _go = _idle = None


class Job:
    def __init__(self, fn, start, end, ahead):
        self.fn = fn
        self.n = ahead
        self.val = [None] * ahead
        self.done = array("i", [-1] * ahead)            # the item each place holds, once done
        self.st = array("i", [start, start, end, 0])    # next to take, next to use, end, over
        self.err = None

    def _next(self):
        """The next item, taken; -1 if none is free now."""
        st = self.st
        if st[0] >= st[2] or st[0] >= st[1] + self.n:  # nothing free: no need for the lock
            return -1
        _take.acquire()
        i = st[0]
        if i < st[2] and i < st[1] + self.n and not st[3]:
            st[0] = i + 1
        else:
            i = -1
        _take.release()
        return i

    def _do(self, i, w):
        k = i % self.n
        self.val[k] = self.fn(i, w)
        self.done[k] = i
        did[w] += 1

    def ready(self, i):
        if self.done[i % self.n] == i:
            return True
        if self.err is not None:
            raise self.err
        j = self._next()
        if j >= 0:
            self._do(j, 0)
        return False

    def out(self, i):
        x = self.val[i % self.n]
        self.st[1] = i + 1
        return x


def _worker():
    while True:
        _go.acquire()                   # until share() hands over a job
        job = _job
        try:
            st = job.st
            while not st[3]:
                i = job._next()
                if i >= 0:
                    job._do(i, 1)
                elif st[0] >= st[2]:
                    break               # every item taken
                else:
                    _nap(100)           # `ahead` items past the first core: wait for it to use one
        except Exception as e:          # raised on the first core, by ready()
            job.err = e
        _idle.release()


def start():
    """Start the worker on the other core, once. True if it is running."""
    global ok, _take, _go, _idle
    if ok or _thread is None:
        return ok
    try:
        _take = _thread.allocate_lock()
        _go = _thread.allocate_lock()
        _idle = _thread.allocate_lock()
        _go.acquire()
        _idle.acquire()
        if sys.implementation.name == "micropython":
            _thread.stack_size(8192)    # the C calls use under 2 KB of stack
        _thread.start_new_thread(_worker, ())
        ok = True
    except Exception as e:
        print("pq_dual: no second core:", repr(e))
    return ok


def share(fn, start, end, ahead):
    """A new job, begun on the other core at once. Ends the last one first."""
    global _job
    close()
    _job = Job(fn, start, end, ahead)
    _go.release()
    return _job


def close():
    """End the job, if there is one: wait for the other core to leave it. A run that stops early
    leaves its job open; the next share() or a change of engine closes it."""
    global _job
    if _job is not None:
        _job.st[3] = 1
        _idle.acquire()
        _job = None
