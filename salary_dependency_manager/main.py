import tkinter as tk
from controllers.salary_controller import SalaryController
from views.main_view import MainView

def init_default_positions(controller):
    """Populate initial Leader and Manager positions with sample level dependencies."""
    controller.add_position("Leader")
    controller.add_position("Manager")

    default_rules = [
        ("Leader", 1, "Leader", 1, "2000", "300"),
        ("Leader", 2, "Leader", 1, "S + 500", "B + 100"),
        ("Leader", 3, "Leader", 2, "S + 500", "B + 100"),
        ("Leader", 4, "Leader", 3, "S + 500", "B + 100"),
        ("Manager", 1, "Leader", 4, "S * 1.2", "B + 200"),
        ("Manager", 2, "Manager", 1, "S + 500", "B + 150"),
        ("Manager", 3, "Manager", 2, "S + 500", "B + 150"),
        ("Manager", 4, "Manager", 3, "S + 1000", "B + 300"),
    ]

    for to_pos, to_lvl, from_pos, from_lvl, f_salary, f_bonus in default_rules:
        controller.positions[to_pos].set_dependency(to_lvl, from_pos, from_lvl, f_salary, f_bonus)
        controller.add_dependency(from_pos, from_lvl, to_pos, to_lvl, f_salary, f_bonus)

    controller.calculate_salaries()


def main():
    # Initialize the main window
    root = tk.Tk()
    root.title("Salary Dependency Manager")
    root.geometry("1200x600")

    # Initialize the controller and main window
    controller = SalaryController()
    app = MainView(root, controller)

    # Pass the main window reference to the controller
    controller.main_view = app

    # Populate default positions and calculate initial salaries
    init_default_positions(controller)

    # Start the main event loop
    root.mainloop()

if __name__ == '__main__':
    main()