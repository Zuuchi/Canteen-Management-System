import tkinter as tk
from tkinter import ttk, messagebox
import random
import os

FILENAME = "Student Data.txt"

class Student:
    def __init__(self, first_name, last_name, student_id=None, balance=0.0):
        self.first_name = first_name
        self.last_name = last_name
        self.student_id = student_id if student_id else self.generate_student_id()
        self.balance = balance

    def generate_student_id(self):
        random_number = random.randint(100, 999)
        return f"{self.first_name[:3].upper()}{random_number}{self.last_name[-2:].upper()}"

    def deposit(self, amount):
        self.balance += amount

    def make_purchase(self, total_cost):
        if total_cost <= self.balance:
            self.balance -= total_cost
            return True
        return False

    def generate_receipt(self, items, total_cost):
        receipt = f"\n{'='*30}\n        CANTEEN RECEIPT\n{'='*30}\n"
        receipt += f"Student Names: {self.first_name} {self.last_name}\n"
        receipt += f"{'-'*30}\n"
        for item, (price, quantity) in items.items():
            receipt += f"{item:<15} x{quantity:<3} {price*quantity:>7} Ugx\n"
        receipt += f"{'-'*30}\n"
        receipt += f"Total: {total_cost:.2f} Ugx\n"
        receipt += f"New Balance: {self.balance:.2f} Ugx\n"
        receipt += f"{'='*30}\n"

        receipt_filename = f"receipt_{self.student_id}.txt"
        with open(receipt_filename, "w") as file:
            file.write(receipt)

        return f"Receipt saved to {receipt_filename}"

class Canteen:
    def __init__(self):
        self.students = {}
        self.menu = {
            "Samosa": 2000, "Chapati": 1500, "Mandazi": 1000, "Rolex": 5000,
            "Fried Rice": 7000, "Chicken Wings": 12000, "Juice": 3000,
            "Water": 1500, "Soda": 2500, "Ice Cream": 5000, "Chips": 8000
        }
        self.load_students()

    def load_students(self):
        if os.path.exists(FILENAME):
            with open(FILENAME, "r") as file:
                for line in file:
                    student_id, first_name, last_name, balance = line.strip().split(",")
                    self.students[student_id] = Student(first_name, last_name, student_id, float(balance))

    def save_students(self):
        with open(FILENAME, "w") as file:
            for student in self.students.values():
                file.write(f"{student.student_id},{student.first_name},{student.last_name},{student.balance}\n")

    def add_student(self, first_name, last_name):
        student = Student(first_name, last_name)
        while student.student_id in self.students:
            student.student_id = student.generate_student_id()
        self.students[student.student_id] = student
        self.save_students()
        return student.student_id

    def record_deposit(self, student_id, amount):
        if student_id in self.students:
            self.students[student_id].deposit(amount)
            self.save_students()
            return True
        return False

    def make_purchase(self, student_id, items_with_qty):
        if student_id not in self.students:
            return "Student ID not found."

        selected_items = {}
        total_cost = 0

        for item, qty in items_with_qty.items():
            if item not in self.menu:
                return f"Item '{item}' not available."
            if qty <= 0:
                return f"Invalid quantity for item '{item}'."
            price = self.menu[item]
            selected_items[item] = (price, qty)
            total_cost += price * qty

        if self.students[student_id].make_purchase(total_cost):
            self.save_students()
            return self.students[student_id].generate_receipt(selected_items, total_cost)
        return "Insufficient balance."

    def generate_report(self):
        with open("transaction_report.txt", "w") as file:
            for student in self.students.values():
                file.write(f"{student.student_id},{student.first_name} {student.last_name},{student.balance:.2f} Ugx\n")
        return "Report generated successfully."

# ----------------------------- GUI -----------------------------
class CanteenGUI:
    def __init__(self, root):
        self.canteen = Canteen()
        self.root = root
        self.root.title("BSK Canteen Management System")
        self.root.geometry("700x450")
        self.root.configure(bg="#e1e1e1")

        self.style = ttk.Style()
        self.style.configure("TButton", font=("Arial", 15), padding=5)
        self.style.configure("TLabel", font=("Arial", 15))

        btn1 = tk.Button(root, text="Add Student", command=self.open_add_student, width=16, bg="#2196f3", fg="white", font=("Arial", 12))
        btn1.pack(pady=15)

        btn2 = tk.Button(root, text="Deposit Money", command=self.open_deposit_money, width=16, bg="#008000", fg="white", font=("Arial", 12))
        btn2.pack(pady=15)

        btn3 = tk.Button(root, text="Make Purchase", command=self.open_make_purchase, width=16, bg="#FFA500", fg="white", font=("Arial", 12))
        btn3.pack(pady=15)

        btn4 = tk.Button(root, text="View Students", command=self.view_students, width=16, bg="#2a6496", fg="white", font=("Arial", 12))
        btn4.pack(pady=15)

        btn5 = tk.Button(root, text="Generate Report", command=self.generate_report, width=16, bg="#800080", fg="white", font=("Arial", 12))
        btn5.pack(pady=15)

        btn6 = tk.Button(root, text="Exit", command=self.exit1, width=16, bg="#FF0000", fg="white", font=("Arial", 12))
        btn6.pack(pady=15)

    def open_add_student(self):
        self.create_simple_popup("Add Student", ["First Name:", "Last Name:"], self.add_student)

    def open_deposit_money(self):
        self.create_simple_popup("Deposit Money", ["Student ID:", "Amount(Ugx)"], self.deposit_money)

    def open_make_purchase(self):
        window = tk.Toplevel()
        window.title("Make Purchase")
        window.configure(bg="#dfe7f2")

        lbl_id = tk.Label(window, text="Student ID:", font=("Arial", 12, "bold"), bg="#ffffff")
        lbl_id.grid(row=0, column=0, padx=10, pady=10)
        self.purchase_id_entry = tk.Entry(window, font=("Arial", 12))
        self.purchase_id_entry.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        lbl_menu = tk.Label(window, text="Select Items and Quantity:", font=("Arial", 12, "bold"), bg="#ffffff")
        lbl_menu.grid(row=1, column=0, columnspan=3, padx=10, pady=10, sticky="w")

        self.menu_vars = []
        self.qty_entries = []

        def toggle_qty_entry(var, entry):
            if var.get() == 1:
                entry.config(state="normal")
                if entry.get() == "" or entry.get() == "0":
                    entry.delete(0, tk.END)
                    entry.insert(0, "1")
            else:
                entry.config(state="disabled")
                entry.delete(0, tk.END)
                entry.insert(0, "0")

        for idx, (item, price) in enumerate(self.canteen.menu.items()):
            var = tk.IntVar()
            chk = tk.Checkbutton(window, text=f"{item} ({price} Ugx)", variable=var, bg="#ffffff", font=("Arial", 11))
            chk.grid(row=2 + idx, column=0, sticky="w", padx=10, pady=2)
            qty_entry = tk.Entry(window, width=5, font=("Arial", 11), state="disabled")
            qty_entry.grid(row=2 + idx, column=1, padx=5, pady=2)

            var.trace_add("write", lambda *args, v=var, e=qty_entry: toggle_qty_entry(v, e))

            self.menu_vars.append((var, item))
            self.qty_entries.append(qty_entry)

        submit_btn = tk.Button(window, text="Submit", command=self.make_purchase, bg="#4caf50", fg="white", font=("Arial", 12))
        submit_btn.grid(row=2 + len(self.canteen.menu), column=0, columnspan=3, pady=20)

    def create_simple_popup(self, title, fields, command):
        window = tk.Toplevel()
        window.title(title)
        window.configure(bg="#dfe7f2")
        entries = {}

        for idx, field in enumerate(fields):
            lbl = tk.Label(window, text=field, font=("Arial", 12), bg="#dfe7f2")
            lbl.grid(row=idx, column=0, padx=10, pady=10)
            entry = tk.Entry(window, font=("Arial", 12))
            entry.grid(row=idx, column=1, padx=10, pady=10)
            entries[field] = entry

        def on_submit():
            values = {field: entries[field].get().strip() for field in fields}
            command(values)
            window.destroy()

        submit_btn = tk.Button(window, text="Submit", command=on_submit, bg="#4caf50", fg="white", font=("Arial", 12))
        submit_btn.grid(row=len(fields), column=0, columnspan=2, pady=20)

    def add_student(self, data):
        first_name = data["First Name:"]
        last_name = data["Last Name:"]
        if first_name and last_name:
            student_id = self.canteen.add_student(first_name, last_name)
            messagebox.showinfo("Success", f"Student added! ID: {student_id}")
        else:
            messagebox.showwarning("Input Error", "Please fill all fields.")

    def deposit_money(self, data):
        student_id = data["Student ID:"].strip()
        try:
            amount = float(data["Amount(Ugx)"])
            if amount <= 0:
                raise ValueError
            if self.canteen.record_deposit(student_id, amount):
                messagebox.showinfo("Success", "Deposit successful.")
            else:
                messagebox.showerror("Error", "Student ID not found.")
        except ValueError:
            messagebox.showerror("Error", "Invalid amount.")

    def make_purchase(self):
        student_id = self.purchase_id_entry.get().strip()
        items_with_qty = {}

        for (var, item), qty_entry in zip(self.menu_vars, self.qty_entries):
            if var.get() == 1:
                qty_str = qty_entry.get().strip()
                if not qty_str.isdigit() or int(qty_str) <= 0:
                    messagebox.showerror("Invalid Quantity", f"Please enter a valid quantity for {item}")
                    return
                items_with_qty[item] = int(qty_str)

        if not items_with_qty:
            messagebox.showwarning("Selection Error", "Please select at least one item and enter quantity.")
            return

        result = self.canteen.make_purchase(student_id, items_with_qty)
        if "Receipt saved to" in result:
            messagebox.showinfo("Success", result)
        else:
            messagebox.showerror("Error", result)

    def view_students(self):
        window = tk.Toplevel()
        window.title("All Students")
        window.configure(bg="#ffffff")

        text = tk.Text(window, font=("Courier", 10))
        text.pack(expand=1, fill="both")

        header = f"{'ID':<15} {'First Name':<15} {'Last Name':<15} {'Balance':<10}\n"
        text.insert(tk.END, header)
        text.insert(tk.END, "-"*60 + "\n")
        for student in self.canteen.students.values():
            line = f"{student.student_id:<15} {student.first_name:<15} {student.last_name:<15} {student.balance:<10.2f}\n"
            text.insert(tk.END, line)

    def generate_report(self):
        message = self.canteen.generate_report()
        messagebox.showinfo("Report", message)

    def exit1(self):
        self.root.destroy()

# ----------------------------- Run Application -----------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = CanteenGUI(root)
    root.mainloop()
