# To-Do List App | Flask-Based Task Manager

A modern and efficient **Task Management App** built with **Flask** and **SQLAlchemy ORM**, featuring **user authentication**, **CRUD operations**, and a **clean, responsive interface**.  
This project allows both **guest users** and **registered users** to create, edit, complete, and delete tasks effortlessly.

**Live Demo:** https://todolist-flax-seven.vercel.app/

---

## Features

- **User Authentication**
  - Register, Login, and Logout functionality using Flask-Login
  - Secure password hashing with Werkzeug
  - Guest users can create tasks without logging in
  - Automatically assigns guest tasks to a user upon registration/login

- **Task Management**
  - Add new tasks
  - Edit task titles dynamically
  - Mark tasks as completed / uncompleted
  - Delete tasks
  - Separate sections for *pending* and *completed* tasks
  - Task ownership protection (users can modify only their own tasks)

- **Database Integration**
  - SQLite database managed through SQLAlchemy ORM
  - Auto table creation
  - User-task relational mapping

- **Frontend**
  - Responsive UI built using HTML, CSS, and Bootstrap
  - Flash messages for feedback (success/error/info)

---

## Tech Stack

**Backend:** Flask, Flask-Login, SQLAlchemy  
**Frontend:** HTML, CSS, Bootstrap  
**Database:** SQLite  
**Other Tools:** VS Code, Git, GitHub  

---

## Installation & Setup
```bash

git clone https://github.com/alameen-r/todo-list-flask.git
cd todo-list-flask

python -m venv env
env\Scripts\activate

pip install -r requirements.txt

python app.py



