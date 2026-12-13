"""Read-only subset of authenticated NativeAX291745fe; no action bindings."""
import ctypes as C

class NativeAX:
    """Public, bounded AX calls in the already trusted Sentinel process."""

    class Point(C.Structure):
        _fields_ = [('x', C.c_double), ('y', C.c_double)]

    class Size(C.Structure):
        _fields_ = [('width', C.c_double), ('height', C.c_double)]

    def __init__(self, seconds_left):
        self.left = seconds_left
        self.refs = []
        self.a = C.CDLL('/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices')
        self.f = C.CDLL('/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation')
        bindings = [
            (self.a, 'AXIsProcessTrusted', [], C.c_bool),
            (self.a, 'AXUIElementCreateApplication', [C.c_int], C.c_void_p),
            (self.a, 'AXUIElementSetMessagingTimeout', [C.c_void_p, C.c_float], C.c_int),
            (self.a, 'AXUIElementCopyAttributeValue', [C.c_void_p, C.c_void_p, C.POINTER(C.c_void_p)], C.c_int),
            (self.a, 'AXValueGetValue', [C.c_void_p, C.c_int, C.c_void_p], C.c_bool),
            (self.f, 'CFStringCreateWithCString', [C.c_void_p, C.c_char_p, C.c_uint], C.c_void_p),
            (self.f, 'CFStringGetCString', [C.c_void_p, C.c_char_p, C.c_long, C.c_uint], C.c_bool),
            (self.f, 'CFArrayGetCount', [C.c_void_p], C.c_long),
            (self.f, 'CFArrayGetValueAtIndex', [C.c_void_p, C.c_long], C.c_void_p),
            (self.f, 'CFGetTypeID', [C.c_void_p], C.c_ulong),
            (self.f, 'CFArrayGetTypeID', [], C.c_ulong),
            (self.f, 'CFStringGetTypeID', [], C.c_ulong),
            (self.f, 'CFBooleanGetTypeID', [], C.c_ulong),
            (self.f, 'CFBooleanGetValue', [C.c_void_p], C.c_bool),
            (self.f, 'CFRelease', [C.c_void_p], None),
        ]
        for lib, name, arguments, result in bindings:
            fn = getattr(lib, name)
            fn.argtypes = arguments
            fn.restype = result
        assert self.a.AXIsProcessTrusted(), 'Existing AX trust absent; no permission change attempted'

    def __enter__(self):
        return self

    def __exit__(self, *_):
        for ref in reversed(self.refs):
            self.f.CFRelease(ref)
        self.refs.clear()

    def hold(self, ref):
        assert ref, 'Native API returned no object'
        self.refs.append(ref)
        return ref

    def string(self, text):
        return self.hold(self.f.CFStringCreateWithCString(None, text.encode('utf-8'), 0x08000100))

    def limit(self, element):
        seconds = min(1.0, self.left() - 0.05)
        assert seconds > 0, 'Original observation deadline expired'
        code = self.a.AXUIElementSetMessagingTimeout(element, seconds)
        assert code == 0, {'function': 'AXUIElementSetMessagingTimeout', 'AXError': code}

    def application(self, pid):
        app = self.hold(self.a.AXUIElementCreateApplication(pid))
        self.limit(app)
        return app

    def copy(self, element, attribute):
        self.limit(element)
        out = C.c_void_p()
        code = self.a.AXUIElementCopyAttributeValue(element, self.string(attribute), C.byref(out))
        assert code == 0, {'attribute': attribute, 'AXError': code}
        return self.hold(out.value)

    def text(self, element, attribute):
        value = self.copy(element, attribute)
        assert self.f.CFGetTypeID(value) == self.f.CFStringGetTypeID(), attribute
        data = C.create_string_buffer(16384)
        assert self.f.CFStringGetCString(value, data, len(data), 0x08000100), attribute
        return data.value.decode('utf-8')

    def boolean(self, element, attribute):
        value = self.copy(element, attribute)
        assert self.f.CFGetTypeID(value) == self.f.CFBooleanGetTypeID(), attribute
        return bool(self.f.CFBooleanGetValue(value))

    def array(self, element, attribute):
        value = self.copy(element, attribute)
        assert self.f.CFGetTypeID(value) == self.f.CFArrayGetTypeID(), attribute
        count = self.f.CFArrayGetCount(value)
        assert 0 <= count <= 64, {'attribute': attribute, 'unexpectedDirectChildCount': count}
        return [self.f.CFArrayGetValueAtIndex(value, index) for index in range(count)]

    def geometry(self, window):
        position, size = self.Point(), self.Size()
        assert self.a.AXValueGetValue(self.copy(window, 'AXPosition'), 1, C.byref(position))
        assert self.a.AXValueGetValue(self.copy(window, 'AXSize'), 2, C.byref(size))
        return {'X': position.x, 'Y': position.y, 'Width': size.width, 'Height': size.height}

