import tkinter as tk
from tkinter import messagebox, filedialog
import sqlite3

class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SQLite-based To-Do Application")
        self.root.geometry("500x400")
        self.root.config(bg="#f7f7f7")

        # --- Database Setup ---
        self.conn = sqlite3.connect("todo.db")
        self.cursor = self.conn.cursor()
        self.create_table()

        # --- UI Components ---
        tk.Label(root, text="📝 SQLite To-Do List", font=("Arial", 16, "bold"), bg="#f7f7f7").pack(pady=10)

        # Task Entry
        self.task_entry = tk.Entry(root, font=("Arial", 12), width=40)
        self.task_entry.pack(pady=5)

        # Buttons Frame
        btn_frame = tk.Frame(root, bg="#f7f7f7")
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="➕ Add Task", command=self.add_task, bg="#4CAF50", fg="white", width=12).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="✏️ Update Task", command=self.update_task, bg="#2196F3", fg="white", width=12).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="🗑 Delete Task", command=self.delete_task, bg="#f44336", fg="white", width=12).grid(row=0, column=2, padx=5)

        # Listbox
        self.task_listbox = tk.Listbox(root, font=("Arial", 12), selectmode=tk.SINGLE)
        self.task_listbox.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        self.task_listbox.bind("<<ListboxSelect>>", self.load_selected_task)

        # Export Button
        tk.Button(root, text="📂 Export Tasks", command=self.export_tasks, bg="#9C27B0", fg="white", width=15).pack(pady=10)

        # Load tasks from DB
        self.load_tasks()

    # --- Database Setup ---
    def create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task TEXT NOT NULL
            )
        """)
        self.conn.commit()

    # --- CRUD Operations ---
    def add_task(self):
        task = self.task_entry.get().strip()
        if task == "":
            messagebox.showwarning("Input Error", "Task cannot be empty!")
            return
        self.cursor.execute("INSERT INTO tasks (task) VALUES (?)", (task,))
        self.conn.commit()
        self.task_entry.delete(0, tk.END)
        self.load_tasks()
        messagebox.showinfo("Success", "Task added successfully!")

    def load_tasks(self):
        self.task_listbox.delete(0, tk.END)
        self.cursor.execute("SELECT * FROM tasks")
        tasks = self.cursor.fetchall()
        for task in tasks:
            self.task_listbox.insert(tk.END, f"{task[0]}. {task[1]}")

    def load_selected_task(self, event):
        selected = self.task_listbox.curselection()
        if selected:
            task_text = self.task_listbox.get(selected[0])
            task_name = task_text.split(". ", 1)[1]
            self.task_entry.delete(0, tk.END)
            self.task_entry.insert(0, task_name)

    def update_task(self):
        selected = self.task_listbox.curselection()
        if not selected:
            messagebox.showwarning("Selection Error", "Please select a task to update.")
            return
        new_task = self.task_entry.get().strip()
        if new_task == "":
            messagebox.showwarning("Input Error", "Task cannot be empty!")
            return

        task_id = int(self.task_listbox.get(selected[0]).split(".")[0])
        self.cursor.execute("UPDATE tasks SET task=? WHERE id=?", (new_task, task_id))
        self.conn.commit()
        self.task_entry.delete(0, tk.END)
        self.load_tasks()
        messagebox.showinfo("Updated", "Task updated successfully!")

    def delete_task(self):
        selected = self.task_listbox.curselection()
        if not selected:
            messagebox.showwarning("Selection Error", "Please select a task to delete.")
            return

        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this task?")
        if confirm:
            task_id = int(self.task_listbox.get(selected[0]).split(".")[0])
            self.cursor.execute("DELETE FROM tasks WHERE id=?", (task_id,))
            self.conn.commit()
            self.load_tasks()
            messagebox.showinfo("Deleted", "Task deleted successfully!")

    def export_tasks(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt")],
            title="Save Task List As"
        )
        if not file_path:
            return
        self.cursor.execute("SELECT task FROM tasks")
        tasks = [t[0] for t in self.cursor.fetchall()]
        with open(file_path, "w") as f:
            for t in tasks:
                f.write(f"- {t}\n")
        messagebox.showinfo("Exported", "Tasks exported successfully!")

    def __del__(self):
        self.conn.close()

# --- Run the App ---
if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()
