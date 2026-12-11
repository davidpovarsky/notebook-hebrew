"""Unchanged NativeAX class reused from PRO-02 helper03.
Original file SHA256 8014333c6454fe843137799dad6e4b6e43a29a5afd3bf92beaa56050385e3aa0.
Only the class is imported; its picker driver and actions are not executed.
Sidebar invokes read-only methods only. Existing trust is required, never changed.
"""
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
        self.g = C.CDLL('/System/Library/Frameworks/CoreGraphics.framework/CoreGraphics')
        bindings = [
            (self.a, 'AXIsProcessTrusted', [], C.c_bool),
            (self.a, 'AXUIElementCreateApplication', [C.c_int], C.c_void_p),
            (self.a, 'AXUIElementSetMessagingTimeout', [C.c_void_p, C.c_float], C.c_int),
            (self.a, 'AXUIElementCopyAttributeValue', [C.c_void_p, C.c_void_p, C.POINTER(C.c_void_p)], C.c_int),
            (self.a, 'AXUIElementSetAttributeValue', [C.c_void_p, C.c_void_p, C.c_void_p], C.c_int),
            (self.a, 'AXUIElementPerformAction', [C.c_void_p, C.c_void_p], C.c_int),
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
            (self.g, 'CGEventCreateKeyboardEvent', [C.c_void_p, C.c_ushort, C.c_bool], C.c_void_p),
            (self.g, 'CGEventSetFlags', [C.c_void_p, C.c_ulonglong], None),
            (self.g, 'CGEventKeyboardSetUnicodeString', [C.c_void_p, C.c_ulong, C.POINTER(C.c_ushort)], None),
            (self.g, 'CGEventPost', [C.c_uint, C.c_void_p], None),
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
        assert self.a.AXUIElementSetMessagingTimeout(element, seconds) == 0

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

    def focused_window(self, bound):
        app = self.application(bound['pid'])
        assert self.boolean(app, 'AXFrontmost'), 'Bound picker is not frontmost'
        window = self.copy(app, 'AXFocusedWindow')
        assert self.text(window, 'AXTitle') == 'Open', 'Focused native window is not Open'
        assert self.geometry(window) == bound['bounds'], 'Focused native window bounds differ'
        return window

    def sheets(self, window):
        return [child for child in self.array(window, 'AXChildren') if self.text(child, 'AXRole') == 'AXSheet']

    def path_field(self, window, require_focus=False):
        sheets = self.sheets(window)
        if not sheets:
            return None
        assert len(sheets) == 1, 'Expected one native Go To Folder sheet'
        fields = [child for child in self.array(sheets[0], 'AXChildren') if self.text(child, 'AXRole') == 'AXTextField']
        assert len(fields) == 1, 'Expected one native path text field'
        if require_focus:
            assert self.boolean(fields[0], 'AXFocused'), 'Native path text field is not focused'
        return self.text(fields[0], 'AXValue')

    def keyboard(self, keycode, flags=0, text=None):
        assert self.left() > 0.1, 'Original observation deadline expired before keyboard dispatch'
        encoded = text.encode('utf-16-le') if text is not None else None
        units = (C.c_ushort * (len(encoded) // 2)).from_buffer_copy(encoded) if encoded else None
        events = [self.hold(self.g.CGEventCreateKeyboardEvent(None, keycode, down)) for down in (True, False)]
        for event in events:
            self.g.CGEventSetFlags(event, flags)
            if units is not None:
                self.g.CGEventKeyboardSetUnicodeString(event, len(units), units)
        for event in events:
            self.g.CGEventPost(0, event)
