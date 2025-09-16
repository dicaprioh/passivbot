# Minimal shim for prettytable used by passivbot when the real package isn't installed.
# Provides PrettyTable with get_string / add_row used in the codebase.
class PrettyTable:
    def __init__(self, field_names=None):
        self.field_names = field_names or []
        self.rows = []
        self.align = {}
        self.title = None

    def add_row(self, row):
        self.rows.append(row)

    def get_string(self, border=False, padding_width=1):
        # very small implementation: produce a simple multiline table
        out = []
        if self.title:
            out.append(self.title)
        for r in self.rows:
            out.append(" | ".join(str(x) for x in r))
        return "\n".join(out)

    def __str__(self):
        return self.get_string()

