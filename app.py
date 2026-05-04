import tkinter as tk
import json
import os
from datetime import datetime

NOTES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'notes.json')

BG_DARK   = '#0a0a14'
BG_CARD   = '#13131f'
BG_INPUT  = '#0d0d1a'
ACCENT    = '#FCE300'
CYAN      = '#00D4FF'
TEXT      = '#c8c8e0'
MUTED     = '#333348'
RED       = '#FF003C'
BORDER    = '#1a1a2e'


def load_notes():
    if os.path.exists(NOTES_FILE):
        with open(NOTES_FILE, 'r') as f:
            return json.load(f)
    return []


def save_notes(notes):
    with open(NOTES_FILE, 'w') as f:
        json.dump(notes, f, indent=2)


class StickyApp:
    def __init__(self, root):
        self.root = root
        self.root.title('Sticky Notes')
        self.root.configure(bg=BG_DARK)
        self.root.geometry('420x620')
        self.notes = load_notes()
        self.build_ui()

    def build_ui(self):
        # Header
        header = tk.Frame(self.root, bg=BG_DARK, pady=14)
        header.pack(fill='x', padx=16)

        tk.Label(header, text='STICKY NOTES', bg=BG_DARK, fg=ACCENT,
                 font=('Courier', 14, 'bold')).pack(side='left')

        tk.Button(header, text='+ Add Note', bg=BG_DARK, fg=ACCENT,
                  font=('Courier', 10), relief='flat', cursor='hand2',
                  highlightbackground=ACCENT, highlightthickness=1,
                  command=self.open_add_dialog).pack(side='right')

        tk.Frame(self.root, bg=ACCENT, height=1).pack(fill='x')

        # Scrollable area
        container = tk.Frame(self.root, bg=BG_DARK)
        container.pack(fill='both', expand=True, padx=8, pady=8)

        self.canvas = tk.Canvas(container, bg=BG_DARK, highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient='vertical', command=self.canvas.yview)
        self.notes_frame = tk.Frame(self.canvas, bg=BG_DARK)

        self.notes_frame.bind('<Configure>',
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox('all')))

        self.canvas.create_window((0, 0), window=self.notes_frame, anchor='nw')
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        self.render_notes()

    def render_notes(self):
        for widget in self.notes_frame.winfo_children():
            widget.destroy()

        if not self.notes:
            tk.Label(self.notes_frame, text='No notes yet. Click + Add Note.',
                     bg=BG_DARK, fg=MUTED, font=('Courier', 11),
                     pady=40).pack()
            return

        for i, note in enumerate(self.notes):
            self.build_card(note, i)

    def build_card(self, note, index):
        card = tk.Frame(self.notes_frame, bg=BG_CARD, pady=10, padx=12,
                        highlightbackground=BORDER, highlightthickness=1)
        card.pack(fill='x', padx=8, pady=4)

        title_row = tk.Frame(card, bg=BG_CARD)
        title_row.pack(fill='x')

        tk.Label(title_row, text=note['title'], bg=BG_CARD, fg=ACCENT,
                 font=('Courier', 12, 'bold'), anchor='w').pack(side='left', fill='x', expand=True)

        tk.Button(title_row, text='✕', bg=BG_CARD, fg=RED, font=('Courier', 10),
                  relief='flat', cursor='hand2', bd=0,
                  command=lambda i=index: self.delete_note(i)).pack(side='right')

        tk.Label(card, text=note.get('created', ''), bg=BG_CARD, fg=MUTED,
                 font=('Courier', 9), anchor='w').pack(fill='x')

        tk.Label(card, text=note['content'], bg=BG_CARD, fg=TEXT,
                 font=('Courier', 11), anchor='w', justify='left',
                 wraplength=360).pack(fill='x', pady=(6, 0))

    def open_add_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title('New Note')
        dialog.configure(bg=BG_DARK)
        dialog.geometry('380x320')
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text='Title', bg=BG_DARK, fg=CYAN,
                 font=('Courier', 10, 'bold')).pack(anchor='w', padx=16, pady=(16, 4))

        title_var = tk.StringVar()
        title_entry = tk.Entry(dialog, textvariable=title_var, bg=BG_INPUT, fg=TEXT,
                               font=('Courier', 12), relief='flat', insertbackground=TEXT,
                               highlightbackground=BORDER, highlightthickness=1)
        title_entry.pack(fill='x', padx=16)
        title_entry.focus()

        tk.Label(dialog, text='Note', bg=BG_DARK, fg=CYAN,
                 font=('Courier', 10, 'bold')).pack(anchor='w', padx=16, pady=(12, 4))

        content_text = tk.Text(dialog, bg=BG_INPUT, fg=TEXT, font=('Courier', 11),
                               relief='flat', insertbackground=TEXT, height=7,
                               highlightbackground=BORDER, highlightthickness=1, wrap='word')
        content_text.pack(fill='x', padx=16)

        def save():
            title = title_var.get().strip() or 'Untitled'
            content = content_text.get('1.0', 'end').strip()
            self.notes.append({
                'title': title,
                'content': content,
                'created': datetime.now().strftime('%b %d, %Y %I:%M %p')
            })
            save_notes(self.notes)
            self.render_notes()
            dialog.destroy()

        dialog.bind('<Return>', lambda e: save())

        tk.Button(dialog, text='Save Note', bg=BG_DARK, fg=ACCENT,
                  font=('Courier', 11, 'bold'), relief='flat', cursor='hand2',
                  highlightbackground=ACCENT, highlightthickness=1, pady=6,
                  command=save).pack(fill='x', padx=16, pady=16)

    def delete_note(self, index):
        self.notes.pop(index)
        save_notes(self.notes)
        self.render_notes()


if __name__ == '__main__':
    root = tk.Tk()
    app = StickyApp(root)
    root.mainloop()
