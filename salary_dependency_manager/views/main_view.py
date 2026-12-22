import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from controllers.salary_controller import SalaryController
from views.rule_editor import RuleEditor

class MainView:
    def __init__(self, root, controller):
        self.root = root
        self.root.title('Salary Dependency Manager')
        self.controller = controller

        # Top frame for data entry
        self.frame_top = tk.Frame(root)
        self.frame_top.pack(pady=10)

        self.entry_position = tk.Entry(self.frame_top)
        self.entry_position.grid(row=0, column=0)

        self.button_add = tk.Button(self.frame_top, text="Add position", command=self.add_position)
        self.button_add.grid(row=0, column=1)

        self.button_delete = tk.Button(self.frame_top, text="Delete position", command=self.delete_position)
        self.button_delete.grid(row=0, column=2)

# 5.2. Add a "Save" button that saves the entered information to a CSV file
        self.button_save = tk.Button(self.frame_top, text="Save", command=self.save_to_csv)
        self.button_save.grid(row=0, column=3)

# 5.3. Add a "Load" button that retrieves data from this CSV file and uses it to populate the application interface
        self.button_load = tk.Button(self.frame_top, text="Load", command=self.load_from_csv)
        self.button_load.grid(row=0, column=4)

        # Table displaying positions
        self.tree = ttk.Treeview(root, columns=("Position", "Salary 1", "Bonus 1", "Total 1", "Salary 2", "Bonus 2", "Total 2", "Salary 3", "Bonus 3", "Total 3", "Salary 4", "Bonus 4", "Total 4"), show='headings')
        for col in self.tree['columns']:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(fill=tk.BOTH, expand=True)

        self.tree.bind('<Double-1>', self.open_rule_editor)


    def add_position(self):
        name = self.entry_position.get().strip()
        if not name:
            messagebox.showerror("Error", "The position name cannot be empty.")
            return
        try:
            self.controller.add_position(name)
            self.update_tree()
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def delete_position(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showerror("Error", "Select a position to delete.")
            return

        name = str(self.tree.item(selected_item)['values'][0])
        try:
            self.controller.remove_position(name)
            messagebox.showinfo("Success", f"Position '{name}' has been deleted.")
            self.update_tree()
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def update_tree(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        for name, position in self.controller.positions.items():
            row_data = [name]
            for level in range(4):
                salary_data = position.get_salary_data(level)
                total = salary_data['base_salary'] + salary_data['bonus']
                row_data.extend([salary_data['base_salary'], salary_data['bonus'], total])
            self.tree.insert('', 'end', values=row_data)

    def open_rule_editor(self, event):
        item = self.tree.selection()[0]
        position_name = str(self.tree.item(item)['values'][0])
        RuleEditor(self.root, self.controller, position_name)
        
# Open folder to selected file, reload screen
    def save_to_csv(self):
        """Prompt for a destination path and save the current data to a CSV file."""
        if not self.controller.positions:
            messagebox.showwarning("Warning", "There is no data to save.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Save Salary Data"
        )
        if not file_path:
            return

        try:
            self.controller.save_to_csv(file_path)
            messagebox.showinfo("Success", f"Data has been saved to '{file_path}'.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save file: {e}")

    def load_from_csv(self):
        """Prompt for a CSV file and restore positions, salaries, and dependencies."""
        file_path = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title="Load Salary Data"
        )
        if not file_path:
            return

        try:
            self.controller.load_from_csv(file_path)
            self.update_tree()
            messagebox.showinfo("Success", f"Data has been loaded from '{file_path}'.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file: {e}")

if __name__ == '__main__':
    root = tk.Tk()
    app = MainView(root)
    root.mainloop()
