# The RP2350's second core, for the post-quantum bench: one C call at a time, run there while the
# first core runs another. pq_sig.py uses it with the "c" engine to make two WOTS keys, two FORS
# subtrees or two runs of a search at once.
#
#   begin(fn, *args)    start fn(*args) on the other core
#   end()               wait for it and return what it returned (or raise what it raised)
#
# Every begin() is followed by its end() before the bench's slice can stop, so the other core is
# never left with work when a run is stopped. MicroPython on the RP2350 has no global lock, so the
# two cores really run at once; timers and other scheduled work stay on the first core. Two locks
# pass the work: MicroPython's are plain mutexes, which either core may release.
# Without _thread (the emulator), or if the thread will not start, ok is False and nothing uses it.
import sys

try:
    import _thread
except ImportError:
    _thread = None

ok = False
_job = None
_out = None
_busy = False
_go = _done = None


def _worker():
    global _out
    while True:
        _go.acquire()                   # until begin() hands over a job
        fn, args = _job
        try:
            _out = (True, fn(*args))
        except Exception as e:          # given back to end(), on the first core
            _out = (False, e)
        _done.release()


def start():
    """Start the worker on the other core, once. True if it is running."""
    global ok, _go, _done
    if ok or _thread is None:
        return ok
    try:
        _go = _thread.allocate_lock()
        _done = _thread.allocate_lock()
        _go.acquire()
        _done.acquire()
        if sys.implementation.name == "micropython":
            _thread.stack_size(8192)    # the C calls use under 2 KB of stack
        _thread.start_new_thread(_worker, ())
        ok = True
    except Exception as e:
        print("pq_dual: no second core:", repr(e))
    return ok


def begin(fn, *args):
    global _job, _busy
    if _busy:                           # a begin() whose end() an error skipped
        end()
    _job = (fn, args)
    _busy = True
    _go.release()


def end():
    global _busy
    _done.acquire()
    _busy = False
    good, r = _out
    if not good:
        raise r
    return r
