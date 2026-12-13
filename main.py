import tkinter as tk
from ui.app import LearningHub
import database

def main():
    database.initialize()
    root=tk.Tk(); LearningHub(root); root.mainloop()

if __name__=='__main__': main()
