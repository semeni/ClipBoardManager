import tkinter as tk
from tkinter import messagebox
import pyperclip
import threading
import time

class ClipboardManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Shared Clipboard Manager")
        self.root.geometry("450x550")
        self.root.configure(bg="#f0f0f0")

        # Header
        self.label = tk.Label(root, text="Clipboard History", font=("Arial", 14, "bold"), bg="#f0f0f0")
        self.label.pack(pady=10)
        
        self.sub_label = tk.Label(root, text="Double-click an item to re-copy it", font=("Arial", 9), bg="#f0f0f0", fg="#666")
        self.sub_label.pack()

        # Listbox for history
        self.listbox = tk.Listbox(root, width=50, height=18, font=("Consolas", 10), selectmode=tk.SINGLE)
        self.listbox.pack(padx=20, pady=10)
        
        # Link the Double-Click event to our function
        self.listbox.bind('<Double-Button-1>', self.copy_selected_item)

        # Status area
        self.status_label = tk.Label(root, text="Status: Watching Clipboard...", fg="green", bg="#f0f0f0")
        self.status_label.pack(side=tk.BOTTOM, pady=10)

        # Data storage
        self.last_clip = ""
        self.history = []

        # Start the background monitoring thread
        self.active = True
        self.thread = threading.Thread(target=self.monitor_clipboard, daemon=True)
        self.thread.start()

    def monitor_clipboard(self):
        """Checks for new copies in the background."""
        while self.active:
            try:
                current_clip = pyperclip.paste()
                # Check if it's new and not empty
                if current_clip != self.last_clip and current_clip.strip() != "":
                    self.last_clip = current_clip
                    self.update_ui(current_clip)
            except:
                # If the OS locks the clipboard (conflict), just skip this cycle
                pass
            time.sleep(0.8)

    def update_ui(self, content):
        """Adds new copy to the top of the list."""
        self.history.insert(0, content)
        # Display only first 60 chars in the list for neatness
        display_text = content.replace('\n', ' ')[:60]
        self.root.after(0, lambda: self.listbox.insert(0, f"📋 {display_text}"))

    def copy_selected_item(self, event):
        """Takes the selected item from the list and puts it back on the clipboard."""
        try:
            # Get the index of the clicked item
            index = self.listbox.curselection()[0]
            # Retrieve the full text from our history list
            selected_text = self.history[index]
            
            # Put it back on the system clipboard
            pyperclip.copy(selected_text)
            self.last_clip = selected_text # Update this so the listener doesn't count it as 'new'
            
            # Brief visual feedback
            self.status_label.config(text="Status: Item Re-copied!", fg="blue")
            self.root.after(2000, lambda: self.status_label.config(text="Status: Watching Clipboard...", fg="green"))
        except IndexError:
            pass

if __name__ == "__main__":
    root = tk.Tk()
    app = ClipboardManager(root)
    root.mainloop()