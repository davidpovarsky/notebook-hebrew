"""Exact retained cc0d31 identity primitives; no historical Mac1 path is imported."""
import os,sys,ctypes,errno

class ProcBSDInfo(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint32) for name in (
        'flags', 'status', 'xstatus', 'pid', 'ppid', 'uid', 'gid', 'ruid', 'rgid', 'svuid', 'svgid', 'rfu')]
    _fields_ += [('comm', ctypes.c_char * 16), ('name', ctypes.c_char * 32)]
    _fields_ += [(name, ctypes.c_uint32) for name in ('nfiles', 'pgid', 'jobc', 'tdev', 'tpgid')]
    _fields_ += [('nice', ctypes.c_int32), ('start_sec', ctypes.c_uint64), ('start_usec', ctypes.c_uint64)]


def process_identity(pid):
    # Same public PROC_PIDTBSDINFO layout already checked against the installed Apple SDK.
    assert sys.platform == 'darwin' and ctypes.sizeof(ProcBSDInfo) == 136
    lib = ctypes.CDLL('/usr/lib/libproc.dylib', use_errno=True)
    lib.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int]
    lib.proc_pidinfo.restype = ctypes.c_int
    value = ProcBSDInfo()
    count = lib.proc_pidinfo(pid, 3, 0, ctypes.byref(value), ctypes.sizeof(value))
    if count == 0 and ctypes.get_errno() == errno.ESRCH:
        return None
    if count != ctypes.sizeof(value) or value.pid != pid:
        raise RuntimeError('Unable to identify owned process: pid=%s bytes=%s errno=%s' % (pid, count, ctypes.get_errno()))
    return {'pid': int(value.pid), 'ppid': int(value.ppid), 'pgid': int(value.pgid),
            'birth': [int(value.start_sec), int(value.start_usec)]}


def same_process(first, second):
    return first is not None and second is not None and all(first[key] == second[key] for key in ('pid', 'pgid', 'birth'))


def group_exists(pgid):
    try:
        os.killpg(pgid, 0)
        return True
    except ProcessLookupError:
        return False


