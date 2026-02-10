import os
import shutil
import tkinter as tk
from tkinter import messagebox, simpledialog

class CustomFilePicker(tk.Toplevel):
    def __init__(self, master, title, select_files=True, callback=None):
        super().__init__(master)
        self.title(title)
        self.geometry("600x400")
        self.configure(bg="lightblue")
        self.select_files = select_files
        self.callback = callback

        self.history = []
        self.history_index = -1

        self.path_label = tk.Label(self, text="", bg="lightblue", fg="black", font=("Arial", 10))
        self.path_label.pack(fill=tk.X, pady=5)

        btn_frame = tk.Frame(self, bg="lightblue")
        btn_frame.pack()
        tk.Button(btn_frame, text="Back", command=self.go_back).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Forward", command=self.go_forward).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Drives", command=self.load_drives).pack(side=tk.LEFT, padx=5)

        self.listbox = tk.Listbox(self, bg="white", fg="black", font=("Arial", 10))
        self.listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.listbox.bind("<Double-Button-1>", self.on_double_click)

        self.select_button = tk.Button(self, text="Select", command=self.select_item)
        self.select_button.pack(pady=5)

        self.set_path(None)

    def load_drives(self):
        if os.name == 'nt':
            drives = [f"{d}:/" for d in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if os.path.exists(f"{d}:/")]
        else:
            drives = ['/']
        self.set_path(None, drives)

    def set_path(self, path, entries=None):
        self.path = path
        self.listbox.delete(0, tk.END)
        if entries:
            self.path_label.config(text="Select Drive")
            for entry in entries:
                self.listbox.insert(tk.END, entry)
        elif path is None:
            self.load_drives()
        else:
            try:
                entries = os.listdir(path)
                entries.sort()
                self.path_label.config(text=path)
                for entry in entries:
                    self.listbox.insert(tk.END, entry)
                if self.history_index == -1 or (self.history and self.history[self.history_index] != path):
                    self.history = self.history[:self.history_index+1]
                    self.history.append(path)
                    self.history_index += 1
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def on_double_click(self, event):
        selection = self.listbox.get(tk.ACTIVE)
        if self.path is None:
            self.set_path(selection)
        else:
            selected_path = os.path.join(self.path, selection)
            if os.path.isdir(selected_path):
                self.set_path(selected_path)
            elif self.select_files:
                if self.callback:
                    self.callback(selected_path)
                self.destroy()

    def select_item(self):
        selection = self.listbox.get(tk.ACTIVE)
        if not selection:
            messagebox.showwarning("No selection", "Please select an item")
            return

        if self.path is None:
            full_path = selection
        else:
            full_path = os.path.join(self.path, selection)

        if not os.path.exists(full_path):
            messagebox.showerror("Error", "Selected path does not exist")
            return

        if not self.select_files and not os.path.isdir(full_path):
            messagebox.showerror("Error", "Please select a folder")
            return

        if self.select_files and os.path.isdir(full_path):
            self.set_path(full_path)
            return

        if self.callback:
            self.callback(full_path)
        self.destroy()

    def go_back(self):
        if self.history_index > 0:
            self.history_index -= 1
            self.set_path(self.history[self.history_index])
        elif self.history_index == 0:
            self.set_path(None)

    def go_forward(self):
        if self.history_index + 1 < len(self.history):
            self.history_index += 1
            self.set_path(self.history[self.history_index])

# MAIN
root = tk.Tk()
root.title("File Manager")
root.geometry('300x600')
root.resizable(True, True)
root.config(bg='lightblue')

font = ("Comic Sans MS", 10)

tk.Label(root, text='File Manager', font=("Comic Sans MS", 15), bg='lightblue').pack(pady=10)

def create_file():
    def callback(folder_path):
        filename = simpledialog.askstring("Create File", "Enter file name:")
        if filename:
            try:
                with open(os.path.join(folder_path, filename), 'w') as f:
                    pass
                messagebox.showinfo("Success", "File created successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))
    CustomFilePicker(root, "Select folder to create file", select_files=False, callback=callback)

def create_folder():
    def callback(folder_path):
        name = simpledialog.askstring("Create Folder", "Enter folder name:")
        if name:
            try:
                os.makedirs(os.path.join(folder_path, name))
                messagebox.showinfo("Success", "Folder created successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))
    CustomFilePicker(root, "Select parent folder", select_files=False, callback=callback)

def open_file():
    def callback(file_path):
        try:
            os.startfile(file_path)
        except Exception as e:
            messagebox.showerror("Error", str(e))
    CustomFilePicker(root, "Select file to open", select_files=True, callback=callback)

def open_folder():
    def callback(folder_path):
        try:
            os.startfile(folder_path)
        except Exception as e:
            messagebox.showerror("Error", str(e))
    CustomFilePicker(root, "Select folder to open", select_files=False, callback=callback)

def delete_file():
    def callback(file_path):
        try:
            os.remove(file_path)
            messagebox.showinfo("Success", "File deleted successfully!")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    CustomFilePicker(root, "Select file to delete", select_files=True, callback=callback)

def delete_folder():
    def callback(folder_path):
        try:
            shutil.rmtree(folder_path)
            messagebox.showinfo("Success", "Folder deleted successfully!")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    CustomFilePicker(root, "Select folder to delete", select_files=False, callback=callback)

def rename_file():
    def callback(file_path):
        new_name = simpledialog.askstring("Rename File", "Enter new file name:")
        if new_name:
            new_path = os.path.join(os.path.dirname(file_path), new_name)
            try:
                os.rename(file_path, new_path)
                messagebox.showinfo("Success", "File renamed successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))
    CustomFilePicker(root, "Select file to rename", select_files=True, callback=callback)

def rename_folder():
    def callback(folder_path):
        new_name = simpledialog.askstring("Rename Folder", "Enter new folder name:")
        if new_name:
            new_path = os.path.join(os.path.dirname(folder_path), new_name)
            try:
                os.rename(folder_path, new_path)
                messagebox.showinfo("Success", "Folder renamed successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))
    CustomFilePicker(root, "Select folder to rename", select_files=False, callback=callback)

def copy_file():
    def callback(file_path):
        def dest_callback(dest_folder):
            try:
                shutil.copy(file_path, dest_folder)
                messagebox.showinfo("Success", "File copied successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))
        CustomFilePicker(root, "Select destination folder", select_files=False, callback=dest_callback)
    CustomFilePicker(root, "Select file to copy", select_files=True, callback=callback)

def copy_folder():
    def callback(src_folder):
        def dest_callback(dest_folder):
            try:
                shutil.copytree(src_folder, os.path.join(dest_folder, os.path.basename(src_folder)))
                messagebox.showinfo("Success", "Folder copied successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))
        CustomFilePicker(root, "Select destination folder", select_files=False, callback=dest_callback)
    CustomFilePicker(root, "Select folder to copy", select_files=False, callback=callback)

def move_file():
    def callback(file_path):
        def dest_callback(dest_folder):
            try:
                shutil.move(file_path, dest_folder)
                messagebox.showinfo("Success", "File moved successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))
        CustomFilePicker(root, "Select destination folder", select_files=False, callback=dest_callback)
    CustomFilePicker(root, "Select file to move", select_files=True, callback=callback)

def move_folder():
    def callback(folder_path):
        def dest_callback(dest_folder):
            try:
                shutil.move(folder_path, dest_folder)
                messagebox.showinfo("Success", "Folder moved successfully!")
            except Exception as e:
                messagebox.showerror("Error", str(e))
        CustomFilePicker(root, "Select destination folder", select_files=False, callback=dest_callback)
    CustomFilePicker(root, "Select folder to move", select_files=False, callback=callback)

def list_files():
    def callback(folder_path):
        try:
            files = os.listdir(folder_path)
            files.sort()
            win = tk.Toplevel(root)
            win.title("Files in Folder")
            win.geometry("400x400")
            lb = tk.Listbox(win, font=("Arial", 10))
            for f in files:
                lb.insert(tk.END, f)
            lb.pack(fill=tk.BOTH, expand=True)
        except Exception as e:
            messagebox.showerror("Error", str(e))
    CustomFilePicker(root, "Select folder to list files", select_files=False, callback=callback)

btns = [
    ("Create a file", create_file),
    ("Create a folder", create_folder),
    ("Open a file", open_file),
    ("Open a folder", open_folder),
    ("Rename a file", rename_file),
    ("Rename a folder", rename_folder),
    ("Copy a file", copy_file),
    ("Copy a folder", copy_folder),
    ("Delete a file", delete_file),
    ("Delete a folder", delete_folder),
    ("Move a file", move_file),
    ("Move a folder", move_folder),
    ("List all files in a folder", list_files)
]
for label, cmd in btns:
    tk.Button(root, text=label, width=25, command=cmd).pack(pady=3)

root.mainloop()
