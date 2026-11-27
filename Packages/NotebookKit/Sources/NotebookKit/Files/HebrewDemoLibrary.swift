import Foundation

/// Real editable examples, kept separate from the original English fixtures and from the user's own files.
enum HebrewDemoLibrary {
    static let trip = "טיולים/טיול לירושלים.md"
    static let reminder = "אישי/תכנון השבוע.md"
    static let intro = "פתקים/ברוכים הבאים.md"
    static var isSelected: Bool { NotebookLocalization.language.hasPrefix("he") }

    @discardableResult
    static func create(at root: URL) -> Bool {
        let manager = FileManager.default
        guard !manager.fileExists(atPath: root.appendingPathComponent(intro).path) else { return false }
        func write(_ name: String, _ text: String) {
            let url = root.appendingPathComponent(name)
            try? manager.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
            try? Data(text.utf8).write(to: url, options: .atomic)
        }
        let tomorrow = Calendar.current.date(byAdding: .day, value: 1, to: .now) ?? .now
        let due = TodoDue(tomorrow, time: false).markdown
        write(intro, """
        # ברוכים הבאים למחברת

        כאן אפשר לכתוב בעברית, לשלב English ומספרים כמו 123, ולשמור הכול בקבצים רגילים.

        ## מה אפשר לנסות?
        - לכתוב **טקסט מודגש**, *נטוי* או ==מסומן==.
        - [ ] ליצור פתק חדש
        - [ ] לפתוח את [[תכנון השבוע]] \(due)
        - [x] לקרוא את פתק ההיכרות

        > [!tip] עברית ואנגלית באותו פתק
        > כל פסקה מקבלת את הכיוון המתאים לתוכן שלה. קוד וכתובות נשארים קריאים.

        ## רשימה ממוספרת
        1. פותחים תיקייה.
        2. יוצרים פתק.
        3. מוסיפים תמונה, קובץ או ציור.

        ## טבלה בעברית
        | פריט | כמות | הערה |
        | --- | ---: | --- |
        | מחברות | 3 | לכתיבה יומיומית |
        | עטים | 12 | Blue וגם שחור |

        ## קוד
        ```swift
        let greeting = "שלום עולם"
        print(greeting)
        ```

        נוסחה מתמטית: $x^2 + y^2 = z^2$.

        [קוד המקור של הגרסה בעברית](https://github.com/davidpovarsky/notebook-hebrew)
        """)
        write(reminder, """
        # תכנון השבוע

        - [ ] להכין רשימת קניות \(due)
        - [ ] להתקשר למשפחה
        - [ ] לסדר את הספרייה 🔁 every week
        - [x] לשמור את הפתקים

        ## רעיונות
        זמן ללימוד, לפיתוח ולמשפחה.
        """)
        write(trip, tripText)
        write("טיולים/תקציב.md", """
        # תקציב לטיול

        | סעיף | מחיר |
        | --- | ---: |
        | נסיעות | ₪120 |
        | אוכל | ₪90 |
        | סך הכול | ₪210 |

        התוכנית המלאה נמצאת ב־[[טיול לירושלים]].
        """)
        write("לימוד/סיכום.adoc", """
        = סיכום לימוד

        == נושא מרכזי

        זהו מסמך AsciiDoc בעברית.

        * מחשבה ראשונה
        * מחשבה נוספת

        NOTE: אפשר לשלב גם קוד באנגלית.

        [source,swift]
        ----
        let count = 3
        ----
        """)
        write("ארכיון/פתק ישן.md", "# פתק ישן\n\nאפשר לשמור כאן פתקים שסיימנו לעבוד עליהם.\n")
        let drawing = root.appendingPathComponent("אישי/מחברת ציור.pdf")
        if let data = NotebookPaper.document(.lined, size: PaperSize.a4.size) { try? data.write(to: drawing) }
        return true
    }

    static let tripText = """
    # טיול לירושלים

    תכנון יום בירושלים עם המשפחה. [[תקציב]] נמצא בפתק נפרד.

    ## לפני שיוצאים
    - [x] לבדוק את מזג האוויר
    - [ ] לקחת מים
    - [ ] לתכנן את הדרך

    ## סדר היום
    1. יציאה בבוקר.
    2. סיור והפסקת אוכל.
    3. חזרה אחר הצהריים.

    A short English paragraph stays left to right.

    וחוזרים לכתוב בעברית, בלי לשנות את כיוון הפסקה האנגלית.
    """
}
