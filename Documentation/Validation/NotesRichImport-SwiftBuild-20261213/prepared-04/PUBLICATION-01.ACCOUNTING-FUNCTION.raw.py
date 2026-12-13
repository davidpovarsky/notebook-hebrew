ACCOUNTING_RESCANS = []

def footprint():
    cutoff = time.monotonic() + min(1.0, max(0.0, END - time.time()))
    mutable = WORK_ROOT / 'build/out'
    def check_time():
        assert time.monotonic() < cutoff and time.time() < END, 'Complete allocation accounting deadline exhausted'
    def walk_error(error):
        raise error
    for attempt in range(1, 4):
        total = 0
        try:
            check_time()
            for owned_root in (ROOT, WORK_ROOT):
                for path, dirs, names in os.walk(owned_root, followlinks=False, onerror=walk_error):
                    check_time()
                    total += os.lstat(path).st_blocks * 512
                    for name in names + dirs:
                        check_time()
                        s = os.lstat(Path(path) / name)
                        if not stat.S_ISDIR(s.st_mode):
                            total += s.st_blocks * 512
            check_time()
            return total
        except FileNotFoundError as error:
            missing = Path(error.filename) if isinstance(error.filename, str) else None
            if error.errno != errno.ENOENT or missing is None or not missing.is_absolute():
                raise
            try:
                relative = missing.relative_to(mutable)
            except ValueError:
                raise error
            if '..' in relative.parts:
                raise error
            event = {'event':'ACCOUNTING_RESCAN','role':ROLE,'at':NOW(),'attempt':attempt,'errno':error.errno,'path':str(missing),'partialBytesDiscarded':total,'completePassRequired':True,'accountingIsSampledNotAtomic':True}
            assert len(ACCOUNTING_RESCANS) < 32 and len((json.dumps(event, sort_keys=True)+'\n').encode()) <= 1024, 'Allocation accounting retry metadata bound exhausted'
            ACCOUNTING_RESCANS.append(event)
            if ROLE != 'observer':
                emit(event)
            if attempt == 3 or time.monotonic() >= cutoff or time.time() >= END:
                raise RuntimeError('Complete allocation accounting unavailable after bounded transient disappearance') from error
    raise RuntimeError('Complete allocation accounting unavailable')

