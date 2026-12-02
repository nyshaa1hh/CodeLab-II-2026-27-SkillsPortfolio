# Student Manager - Python / Tkinter
# Loads student marks from studentMarks.json and lets the user view, sort,
# add, delete and update students. Every change is saved back to the JSON file.
# If studentMarks.json is missing, it is created automatically with the 10 starter students.

import json  # reads and writes JSON files
import os  # builds file paths that work on any computer
import random  # picks a random status message
import tkinter as tk  # the main GUI library (shortened to tk)
from tkinter import messagebox, simpledialog, ttk  # pop-up boxes, input boxes and the table widget

# Pillow is optional and only used to show a picture. The program works without it.
try:  # try to import Pillow
    from PIL import Image, ImageTk  # Image opens pictures, ImageTk makes them usable in Tkinter
except ImportError:  # Pillow is not installed
    Image = None  # remember there is no Image tool
    ImageTk = None  # remember there is no ImageTk tool

# ---------- Settings ----------
try:  # __file__ may not exist in some editors
    folder = os.path.dirname(os.path.abspath(__file__))  # folder where this script sits
except NameError:  # __file__ is not defined
    folder = os.getcwd()  # use the current working folder instead
file_path = os.path.join(folder, "studentMarks.json")  # full path to the JSON data file
icon_path = os.path.join(folder, "student.ico")  # full path to the optional icon / picture file

# Starter data, used only when studentMarks.json does not exist yet
default_students = [  # one dictionary per student
    {"code": 1345, "name": "John Curry", "coursework1": 8, "coursework2": 15, "coursework3": 7, "exam": 45},  # student 1
    {"code": 2345, "name": "Sam Sturtivant", "coursework1": 14, "coursework2": 15, "coursework3": 14, "exam": 77},  # student 2
    {"code": 9876, "name": "Lee Scott", "coursework1": 17, "coursework2": 11, "coursework3": 16, "exam": 99},  # student 3
    {"code": 3724, "name": "Matt Thompson", "coursework1": 19, "coursework2": 11, "coursework3": 15, "exam": 81},  # student 4
    {"code": 1212, "name": "Ron Herrema", "coursework1": 14, "coursework2": 17, "coursework3": 18, "exam": 66},  # student 5
    {"code": 8439, "name": "Jake Hobbs", "coursework1": 10, "coursework2": 11, "coursework3": 10, "exam": 43},  # student 6
    {"code": 2344, "name": "Jo Hyde", "coursework1": 6, "coursework2": 15, "coursework3": 10, "exam": 55},  # student 7
    {"code": 9384, "name": "Gareth Southgate", "coursework1": 5, "coursework2": 6, "coursework3": 8, "exam": 33},  # student 8
    {"code": 8327, "name": "Alan Shearer", "coursework1": 20, "coursework2": 20, "coursework3": 20, "exam": 100},  # student 9
    {"code": 2983, "name": "Les Ferdinand", "coursework1": 15, "coursework2": 17, "coursework3": 18, "exam": 92},  # student 10
]

# Background colour for each option
colours = {"start": "#1e1e2e", "all": "#2a4d69", "one": "#3b3a7a",  # welcome, view all, view one
           "high": "#1f5c3f", "low": "#6b2d2d", "sort": "#7a4a1e",  # highest, lowest, sort
           "add": "#1e6f7a", "delete": "#8a1c3c", "update": "#5a2d82"}  # add, delete, update

# Ring colour around the picture for each grade
ring_colours = {"A": "#2e9e4f", "B": "#2b86c5", "C": "#c9a400",  # green, blue, yellow
                "D": "#e67e00", "F": "#b3261e"}  # orange, red

# Light row colour in the table for each grade
row_colours = {"A": "#d5f5e3", "B": "#d6eaf8", "C": "#fcf3cf",  # light green, blue, yellow
               "D": "#fdebd0", "F": "#fadbd8"}  # light orange, light red

messages = ["Nice choice!", "Here you go!", "Done!", "Looking good!", "All sorted!"]  # random status messages

# Each student is a list: [code, name, coursework1, coursework2, coursework3, exam]
students = []  # starts empty, filled by load_students()

photo = None  # the student picture, set later if it loads successfully


# ---------- Reading and saving the file ----------
def save_students():  # writes the students list to the JSON file
    data = []  # will hold one dictionary per student
    for s in students:  # go through every student
        data.append({"code": s[0], "name": s[1],  # student code and name
                     "coursework1": s[2], "coursework2": s[3],  # first two coursework marks
                     "coursework3": s[4], "exam": s[5]})  # third coursework mark and exam
    try:  # saving could fail (for example if the file is read-only)
        with open(file_path, "w", encoding="utf-8") as file:  # open the file for writing
            json.dump(data, file, indent=2)  # write the list as neat, indented JSON
    except OSError:  # the file could not be written
        messagebox.showerror("File error", "Could not save to:\n" + file_path)  # tell the user


def load_students():  # reads the JSON file into the students list
    students.clear()  # remove any old data first
    rewrite = False  # becomes True if the file must be saved again in the correct JSON format
    text = ""  # the text found inside the file

    if os.path.exists(file_path):  # the file exists
        try:  # reading could fail
            with open(file_path, "r", encoding="utf-8-sig") as file:  # open the file (closes itself afterwards)
                text = file.read().strip()  # read all the text and remove blank space at the ends
        except OSError as error:  # the file cannot be opened (for example a OneDrive online-only file)
            messagebox.showerror("File error", "Could not open:\n" + file_path + "\n\n" + str(error))  # show why
            return  # stop, there is nothing to load

    if text == "":  # the file is missing or empty
        data = default_students  # use the built-in starter students
        rewrite = True  # create a proper studentMarks.json afterwards
    else:  # the file has some text in it
        try:  # try to read it as JSON
            data = json.loads(text)  # turn the JSON text into Python data
        except ValueError:  # it is not valid JSON, so try the old text format (code,name,mark,mark,mark,exam)
            data = []  # will hold one dictionary per line
            for line in text.splitlines():  # go through each line of the file
                parts = [part.strip() for part in line.split(",")]  # split the line at the commas
                if len(parts) == 6:  # a student line has exactly 6 parts (the count line is skipped)
                    data.append(dict(zip(("code", "name", "coursework1", "coursework2", "coursework3", "exam"), parts)))  # label the parts
            if len(data) == 0:  # nothing usable was found
                messagebox.showerror("File error", "studentMarks.json is not valid JSON:\n" + file_path)  # tell the user
                return  # stop, and do not overwrite their file
            rewrite = True  # save it again as proper JSON afterwards

    if isinstance(data, dict):  # the JSON might be wrapped like {"students": [...]}
        data = data.get("students", [])  # take out the list of students

    for item in data:  # go through each student record
        try:  # a record might be missing a field or have a bad value
            students.append([int(item["code"]), str(item["name"]).strip(),  # student code and name
                             int(item["coursework1"]), int(item["coursework2"]),  # first two coursework marks
                             int(item["coursework3"]), int(item["exam"])])  # third coursework mark and exam
        except (KeyError, ValueError, TypeError):  # something was missing or not a number
            print("Skipped a bad record:", item)  # show which record was skipped

    if rewrite:  # the file was missing, empty or in the old format
        save_students()  # write studentMarks.json in the correct JSON format


# ---------- Marks, percentage and grade ----------
def get_total(s):  # works out one student's total mark
    return s[2] + s[3] + s[4] + s[5]  # three coursework marks plus the exam, out of 160


def get_percent(s):  # works out one student's overall percentage
    return get_total(s) / 160 * 100  # total divided by 160, times 100


def get_grade(s):  # works out one student's grade letter
    percent = get_percent(s)  # get the percentage first
    if percent >= 70:  # 70% or more
        return "A"  # top grade
    elif percent >= 60:  # 60% to 69.9%
        return "B"  # second grade
    elif percent >= 50:  # 50% to 59.9%
        return "C"  # third grade
    elif percent >= 40:  # 40% to 49.9%
        return "D"  # fourth grade
    else:  # below 40%
        return "F"  # fail


def record_text(s):  # builds one student's record as text
    coursework = s[2] + s[3] + s[4]  # total of the three coursework marks
    return (f"Name:        {s[1]}\n"  # student's name
            f"Number:      {s[0]}\n"  # student's code
            f"Coursework:  {coursework} / 60\n"  # coursework total out of 60
            f"Exam:        {s[5]} / 100\n"  # exam mark out of 100
            f"Overall:     {get_percent(s):.1f}%\n"  # percentage to 1 decimal place
            f"Grade:       {get_grade(s)}\n")  # grade letter


# ---------- Showing things on screen ----------
def set_theme(theme, student=None):  # changes colours, message and picture
    for widget in (root, menu, title, status, pic, right, summary):  # every widget that has a background
        widget.config(bg=colours[theme])  # set it to the colour for this option

    if theme == "start":  # on the welcome screen
        status.config(text="")  # show no message
    else:  # on any other screen
        status.config(text=random.choice(messages))  # show a random message

    pic.delete("all")  # clear the old picture
    if student is not None:  # only draw if a student was given
        pic.create_oval(2, 2, 88, 88, fill=ring_colours[get_grade(student)],  # circle coloured by grade
                        outline="white", width=3)  # white border around the circle
        if photo is not None:  # the picture loaded successfully
            pic.create_image(45, 45, image=photo)  # draw the picture in the middle
        else:  # no picture available
            pic.create_text(45, 45, text=student[1][0], fill="white",  # draw the first letter of the name
                            font=("Helvetica", 28, "bold"))  # in big bold white letters


def show(text, theme, student=None):  # shows text in the output box
    set_theme(theme, student)  # update the colours and picture
    table.pack_forget()  # hide the table
    summary.pack_forget()  # hide the summary line
    output.pack(fill="both", expand=True)  # show the text box
    output.config(state="normal")  # unlock the text box so we can change it
    output.delete("1.0", tk.END)  # clear the old text
    output.insert(tk.END, text)  # put the new text in
    output.config(state="disabled")  # lock it again so the user cannot type in it


def show_table(rows, theme, summary_text):  # shows many students in the table
    set_theme(theme)  # update the colours (no picture)
    output.pack_forget()  # hide the text box
    table.delete(*table.get_children())  # remove all the old rows
    for s in rows:  # go through each student to show
        coursework = s[2] + s[3] + s[4]  # total of the three coursework marks
        table.insert("", "end", tags=(get_grade(s),),  # add a row, tagged with the grade for its colour
                     values=(s[1], s[0], f"{coursework} / 60", f"{s[5]} / 100",  # name, number, coursework, exam
                             f"{get_percent(s):.1f}%", get_grade(s)))  # percentage and grade
    summary.config(text=summary_text)  # set the summary text
    summary.pack(side="bottom", fill="x", pady=(8, 0))  # show the summary at the bottom
    table.pack(fill="both", expand=True)  # show the table


def has_students():  # checks that there is data to work with
    if len(students) == 0:  # the list is empty
        messagebox.showinfo("No data", "No student records loaded from:\n" + file_path)  # tell the user
        return False  # tell the caller there is no data
    return True  # there is data


# ---------- Asking the user for input ----------
def ask_number(prompt, low, high):  # asks for a whole number in a range
    while True:  # repeat until a valid answer or Cancel
        answer = simpledialog.askstring("Input", f"{prompt} ({low}-{high})")  # show the input box
        if answer is None:  # the user pressed Cancel
            return None  # give up and return nothing
        answer = answer.strip()  # remove spaces at the start and end
        if answer.isdigit() and low <= int(answer) <= high:  # all digits and inside the range
            return int(answer)  # return it as a number
        messagebox.showerror("Invalid", f"Enter a whole number from {low} to {high}.")  # explain the problem


def ask_text(prompt):  # asks for some text
    while True:  # repeat until a valid answer or Cancel
        answer = simpledialog.askstring("Input", prompt)  # show the input box
        if answer is None:  # the user pressed Cancel
            return None  # give up and return nothing
        answer = " ".join(answer.replace(",", " ").split())  # swap commas for spaces and tidy extra spaces
        if answer != "":  # something was typed
            return answer  # return the cleaned text
        messagebox.showerror("Invalid", "This cannot be empty.")  # explain the problem


def find_student(action):  # finds a student by number or name
    text = simpledialog.askstring("Find student", f"Enter name or number to {action}:")  # ask what to search for
    if text is None or text.strip() == "":  # Cancel pressed or nothing typed
        return None  # nothing to search for
    text = text.strip().lower()  # tidy the text and ignore upper/lower case
    for s in students:  # check every student
        if text == str(s[0]) or text in s[1].lower():  # exact number match, or part of the name
            return s  # return the first match
    messagebox.showerror("Not found", "No student matches that name or number.")  # nobody matched
    return None  # return nothing


# ---------- Menu options ----------
def view_all():  # menu option 1
    if not has_students():  # stop if there is no data
        return  # nothing to show
    average = sum(get_percent(s) for s in students) / len(students)  # average percentage of the class
    text = f"Students in class: {len(students)}     Average percentage: {average:.1f}%"  # summary line
    show_table(students, "all", text)  # show everyone in the table


def view_one():  # menu option 2
    if not has_students():  # stop if there is no data
        return  # nothing to show
    s = find_student("view")  # ask which student to view
    if s is not None:  # a student was found
        show(record_text(s), "one", s)  # show that student's record


def highest():  # menu option 3
    if not has_students():  # stop if there is no data
        return  # nothing to show
    best = students[0]  # assume the first student is the best
    for s in students:  # compare with every student
        if get_total(s) > get_total(best):  # this student has a higher total
            best = s  # they become the new best
    show("HIGHEST SCORE\n\n" + record_text(best), "high", best)  # show the top student


def lowest():  # menu option 4
    if not has_students():  # stop if there is no data
        return  # nothing to show
    worst = students[0]  # assume the first student is the worst
    for s in students:  # compare with every student
        if get_total(s) < get_total(worst):  # this student has a lower total
            worst = s  # they become the new worst
    show("LOWEST SCORE\n\n" + record_text(worst), "low", worst)  # show the lowest student


def sort_students():  # menu option 5
    if not has_students():  # stop if there is no data
        return  # nothing to sort
    ascending = messagebox.askyesno("Sort", "Sort lowest to highest?\n(No = highest to lowest)")  # ask which order
    ordered = sorted(students, key=get_total, reverse=not ascending)  # sort a copy by total mark
    if ascending:  # lowest to highest chosen
        text = "Sorted by overall mark: lowest to highest"  # summary for ascending order
    else:  # highest to lowest chosen
        text = "Sorted by overall mark: highest to lowest"  # summary for descending order
    show_table(ordered, "sort", text)  # show the sorted table


def add_student():  # menu option 6
    code = ask_number("Student code", 1000, 9999)  # ask for a 4-digit code
    if code is None:  # user pressed Cancel
        return  # stop adding
    for s in students:  # check every existing student
        if s[0] == code:  # codes must be unique
            messagebox.showerror("Duplicate", "That student code already exists.")  # explain the problem
            return  # stop adding

    name = ask_text("Student name")  # ask for the name
    if name is None:  # user pressed Cancel
        return  # stop adding

    marks = []  # will hold the three coursework marks
    for i in range(1, 4):  # repeat for coursework 1, 2 and 3
        mark = ask_number(f"Coursework mark {i}", 0, 20)  # each coursework is out of 20
        if mark is None:  # user pressed Cancel
            return  # stop adding
        marks.append(mark)  # store the mark

    exam = ask_number("Exam mark", 0, 100)  # exam is out of 100
    if exam is None:  # user pressed Cancel
        return  # stop adding

    new = [code, name, marks[0], marks[1], marks[2], exam]  # build the new student record
    students.append(new)  # add it to the list
    save_students()  # save the list to the JSON file
    show("Student added and saved:\n\n" + record_text(new), "add", new)  # confirm to the user


def delete_student():  # menu option 7
    if not has_students():  # stop if there is no data
        return  # nothing to delete
    s = find_student("delete")  # ask which student to delete
    if s is None:  # no student chosen or found
        return  # stop deleting
    if messagebox.askyesno("Confirm", f"Delete {s[1]}? This cannot be undone."):  # ask the user to confirm
        students.remove(s)  # remove the student from the list
        save_students()  # save the change to the JSON file
        show(f"Deleted {s[1]} ({s[0]}).", "delete")  # confirm to the user


def update_student():  # menu option 8
    if not has_students():  # stop if there is no data
        return  # nothing to update
    s = find_student("update")  # ask which student to update
    if s is None:  # no student chosen or found
        return  # stop updating

    # The number chosen matches the position in the student's list (1 = name, 2-4 = coursework, 5 = exam)
    choice = ask_number("What do you want to update?\n1 Name\n2 Coursework mark 1\n"  # the sub-menu text
                        "3 Coursework mark 2\n4 Coursework mark 3\n5 Exam mark", 1, 5)  # choices 1 to 5
    if choice is None:  # user pressed Cancel
        return  # stop updating

    if choice == 1:  # updating the name
        new_value = ask_text("New name")  # ask for the new name
    elif choice == 5:  # updating the exam mark
        new_value = ask_number("New exam mark", 0, 100)  # exam is out of 100
    else:  # updating a coursework mark
        new_value = ask_number("New coursework mark", 0, 20)  # coursework is out of 20
    if new_value is None:  # user pressed Cancel
        return  # stop updating

    s[choice] = new_value  # replace the chosen field in the student's list
    save_students()  # save the change to the JSON file
    show("Record updated and saved:\n\n" + record_text(s), "update", s)  # confirm to the user


# ---------- Build the window ----------
root = tk.Tk()  # create the main window
root.title("Student Manager")  # text in the title bar
root.geometry("780x560")  # window size in pixels (width x height)

title = tk.Label(root, text="STUDENT MANAGER", font=("Helvetica", 18, "bold"), fg="white")  # heading label
title.pack(fill="x", pady=8)  # place it at the top, stretched across the window

menu = tk.Frame(root)  # a box to hold the picture and buttons
menu.pack(side="left", fill="y", padx=10)  # place it on the left side

right = tk.Frame(root)  # a box for the output area (text box or table)
right.pack(side="right", fill="both", expand=True, padx=10, pady=(0, 10))  # place it on the right, filling the space

output = tk.Text(right, font=("Consolas", 13), wrap="word", state="disabled",  # read-only text box with a fixed-width font
                 padx=20, pady=20, relief="flat")  # inner spacing and no border

style = ttk.Style()  # object that controls table appearance
style.theme_use("clam")  # "clam" theme so the row colours show properly on Windows
style.configure("Treeview", rowheight=30, font=("Helvetica", 11))  # taller rows and a readable font
style.configure("Treeview.Heading", font=("Helvetica", 11, "bold"))  # bold column headings

columns = ("Name", "Number", "Coursework", "Exam", "Overall", "Grade")  # the table's column names
table = ttk.Treeview(right, columns=columns, show="headings")  # create the table, showing only headings
for column, width in zip(columns, (170, 70, 100, 80, 80, 60)):  # pair each column with a width
    table.heading(column, text=column)  # set the column heading text
    table.column(column, width=width, anchor="w" if column == "Name" else "center")  # name left-aligned, others centred
for letter, colour in row_colours.items():  # go through each grade and its colour
    table.tag_configure(letter, background=colour)  # rows tagged with that grade get that colour

summary = tk.Label(right, font=("Helvetica", 12, "bold"), fg="white", anchor="w")  # summary line under the table

pic = tk.Canvas(menu, width=90, height=90, highlightthickness=0)  # drawing area for the student picture
pic.pack(pady=(0, 8))  # place it at the top of the menu

# Window icon and student picture. Both are optional, so any failure is ignored.
if os.path.exists(icon_path):  # only try if the icon file exists
    try:  # setting the icon might fail (for example on Mac or Linux)
        root.iconbitmap(icon_path)  # set the window icon
    except Exception:  # the icon could not be set
        pass  # ignore it and carry on
    try:  # loading the picture might fail
        photo = ImageTk.PhotoImage(Image.open(icon_path).convert("RGBA").resize((70, 70)))  # load, convert and resize it
    except Exception:  # no Pillow, or the file is not a valid picture
        photo = None  # fall back to the first-letter circle

# Menu buttons 
tk.Button(menu, text="1. View all students", width=24, command=view_all).pack(pady=3)  # runs view_all
tk.Button(menu, text="2. View one student", width=24, command=view_one).pack(pady=3)  # runs view_one
tk.Button(menu, text="3. Highest total score", width=24, command=highest).pack(pady=3)  # runs highest
tk.Button(menu, text="4. Lowest total score", width=24, command=lowest).pack(pady=3)  # runs lowest
tk.Button(menu, text="5. Sort students", width=24, command=sort_students).pack(pady=3)  # runs sort_students
tk.Button(menu, text="6. Add a student", width=24, command=add_student).pack(pady=3)  # runs add_student
tk.Button(menu, text="7. Delete a student", width=24, command=delete_student).pack(pady=3)  # runs delete_student
tk.Button(menu, text="8. Update a student", width=24, command=update_student).pack(pady=3)  # runs update_student
tk.Button(menu, text="Quit", width=24, command=root.destroy).pack(pady=3)  # closes the window

status = tk.Label(menu, fg="white", font=("Helvetica", 10, "italic"))  # label for the random message
status.pack(pady=10)  # place it under the buttons

load_students()  # read the JSON file into the students list
show("Welcome! Pick an option on the left.", "start")  # show the welcome screen
root.mainloop()  # start the program and wait for the user to click things