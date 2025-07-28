import tkinter as tk
from tkinter import scrolledtext, messagebox
from tkinter import ttk
from ttkthemes import ThemedTk
import sqlite3
from datetime import datetime
import google.generativeai as genai
from googleapiclient.discovery import build
import webbrowser


genai.configure(api_key="AIzaSyAJKRjQzpRmHTwhJTH98Xy513w7op1h2fk")
model = genai.GenerativeModel('gemini-1.5-flash')

YOUTUBE_API_KEY = "AIzaSyDU8V11cDlc0KtwGi8pav2ZbJe0-wNrhOc"

def search_youtube_video(query):
    youtube = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)

    request = youtube.search().list(
        part="snippet",
        q=query,
        type="video",
        maxResults=1
    )
    response = request.execute()

    if response["items"]:
        video_id = response["items"][0]["id"]["videoId"]
        video_url = f"https://www.youtube.com/watch?v={video_id}"
        return video_url
    else:
        return "No video found."


conn = sqlite3.connect("recipes.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS recipes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ingredients TEXT,
    recipe TEXT,
    created_at TEXT
)
""")
conn.commit()

def generate_recipe():
    user_input = entry.get().strip()
    if not user_input:
        messagebox.showwarning("Input Error", "Please enter some ingredients.")
        return

    prompt = (
        f"Create a detailed recipe using these ingredients: {user_input}. "
        "Include a recipe name, ingredients list, and step-by-step instructions."
    )

    result_box.config(state="normal")
    result_box.delete(1.0, tk.END)
    result_box.insert(tk.END, "Generating recipe, please wait...\n")
    result_box.update()

    response = model.generate_content(prompt)
    recipe_text = response.text

    
    youtube_link = search_youtube_video(user_input + " recipe")

    
    result_box.delete(1.0, tk.END)
    result_box.insert(tk.END, recipe_text + "\n\n🍽️ Watch on YouTube: ")

    
    result_box.insert(tk.END, youtube_link, "youtube_link")
    result_box.config(state="disabled")


def save_recipe():
    ingredients = entry.get().strip()
    recipe = result_box.get(1.0, tk.END).strip()
    if not ingredients or not recipe:
        messagebox.showwarning("Save Error", "Generate a recipe before saving.")
        return
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO recipes (ingredients, recipe, created_at) VALUES (?, ?, ?)",
        (ingredients, recipe, timestamp)
    )
    conn.commit()
    messagebox.showinfo("Saved", "Recipe saved to database!")


def view_saved_recipes():
    view_win = tk.Toplevel(root)
    view_win.title("📜 Saved Recipes")
    view_win.geometry("800x600")
    view_win.configure(bg="black")

    tree = ttk.Treeview(
        view_win,
        columns=("ID", "Ingredients", "Created At"),
        show="headings"
    )
    tree.heading("ID", text="ID")
    tree.heading("Ingredients", text="Ingredients")
    tree.heading("Created At", text="Created At")
    tree.column("ID", width=40)
    tree.column("Ingredients", width=500)
    tree.column("Created At", width=200)
    tree.pack(fill=tk.BOTH, expand=True)

    cursor.execute("SELECT id, ingredients, created_at FROM recipes ORDER BY id DESC")
    rows = cursor.fetchall()
    for row in rows:
        tree.insert("", tk.END, values=row)

    recipe_text = scrolledtext.ScrolledText(
        view_win, width=100, height=15, wrap=tk.WORD,
        bg="black", fg="white", insertbackground="white"
    )
    recipe_text.pack(pady=10)

    def on_select(event):
        selected = tree.selection()
        if selected:
            item = tree.item(selected[0])
            recipe_id = item["values"][0]
            cursor.execute("SELECT recipe FROM recipes WHERE id=?", (recipe_id,))
            recipe_data = cursor.fetchone()
            recipe_text.delete(1.0, tk.END)
            recipe_text.insert(tk.END, recipe_data[0])

    tree.bind("<<TreeviewSelect>>", on_select)

root = ThemedTk(theme="arc")
root.title("🍳 AI Recipe Generator")
root.geometry("800x750")
root.configure(bg="black")

# Styles
style = ttk.Style()
style.theme_use("default")

style.configure("TLabel", font=("Segoe UI", 12), background="black", foreground="white")
style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), background="black", foreground="white")
style.configure("TButton", font=("Segoe UI", 12), padding=8, background="white", foreground="black")
style.map("TButton",
    foreground=[("active", "black"), ("!disabled", "black")],
    background=[("active", "lightgray"), ("!disabled", "white")]
)


header = ttk.Label(root, text="AI Recipe Generator 🍽️", style="Header.TLabel")
header.pack(pady=(20, 10))


label = ttk.Label(root, text="Enter ingredients:")
label.pack(pady=5)

# Input Entry
entry = tk.Entry(root, width=80, font=("Segoe UI", 12), bg="black", fg="white", insertbackground="white")
entry.pack(pady=5, ipady=6)

# Buttons
btn_frame = ttk.Frame(root)
btn_frame.pack(pady=10)

search_btn = ttk.Button(btn_frame, text="Generate Recipe", command=generate_recipe)
search_btn.pack(side=tk.LEFT, padx=5)

save_btn = ttk.Button(btn_frame, text="Save Recipe", command=save_recipe)
save_btn.pack(side=tk.LEFT, padx=5)

view_btn = ttk.Button(btn_frame, text="View Saved Recipes", command=view_saved_recipes)
view_btn.pack(side=tk.LEFT, padx=5)

# Result Box
result_box = scrolledtext.ScrolledText(
    root, width=90, height=25, font=("Segoe UI", 11),
    wrap=tk.WORD, bg="black", fg="white", insertbackground="white"
)
result_box.pack(padx=15, pady=15)
result_box.config(state="disabled")


result_box.tag_config("youtube_link", foreground="cyan", underline=1)


def open_link(event):
    index = result_box.index("@%s,%s" % (event.x, event.y))
    tags = result_box.tag_names(index)
    if "youtube_link" in tags:
        # Get all ranges in pairs
        tag_ranges = result_box.tag_ranges("youtube_link")
        # Iterate over them two at a time
        for i in range(0, len(tag_ranges), 2):
            start_index = tag_ranges[i]
            end_index = tag_ranges[i + 1]
            if result_box.compare(index, ">=", start_index) and result_box.compare(index, "<", end_index):
                link_text = result_box.get(start_index, end_index)
                webbrowser.open(link_text)
                return

result_box.tag_bind("youtube_link", "<Button-1>", open_link)

# Change cursor on hover
def on_hover(event):
    index = result_box.index("@%s,%s" % (event.x, event.y))
    tags = result_box.tag_names(index)
    if "youtube_link" in tags:
        result_box.config(cursor="hand2")
    else:
        result_box.config(cursor="")

result_box.bind("<Motion>", on_hover)

# -------------------- Start App --------------------
root.mainloop()