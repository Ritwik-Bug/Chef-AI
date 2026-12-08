
import os
import sqlite3
from datetime import datetime

import streamlit as st
from google import genai
from googleapiclient.discovery import build


# Page configuration
st.set_page_config(
    page_title="Chef-AI | Your cooking assistant",
    page_icon="🍳",
    layout="centered"
)

DB_PATH = os.path.join(os.path.dirname(__file__), "recipes.db")


# Read API keys securely
def get_secret(name: str) -> str | None:
    """Read a key from Streamlit secrets first, then environment variables."""
    try:
        value = st.secrets.get(name)
        if value:
            return str(value)
    except Exception:
        pass

    return os.getenv(name)


# Database connection
def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)

    conn.execute(
        """CREATE TABLE IF NOT EXISTS recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ingredients TEXT,
            recipe TEXT,
            created_at TEXT
        )"""
    )

    conn.commit()
    return conn


# Generate recipe using Gemini AI
def generate_recipe(ingredients: str) -> str:
    api_key = get_secret("GEMINI_API_KEY") or get_secret("GOOGLE_API_KEY")

    if not api_key:
        raise RuntimeError(
            "Gemini API key is missing. Add GEMINI_API_KEY in Streamlit Secrets."
        )

    client = genai.Client(api_key=api_key)

    prompt = (
        f"Create a detailed, beginner-friendly recipe using these ingredients: {ingredients}. "
        "Include a recipe name, preparation/cooking time, ingredients with quantities, "
        "and clear numbered step-by-step instructions. Mention reasonable substitutions "
        "where useful. Do not assume ingredients the user did not list are available; "
        "label pantry staples separately."
    )

    response = client.models.generate_content(
        model="model="gemini-3.5-flash-lite",",
        contents=prompt,
    )

    if not response.text:
        raise RuntimeError(
            "Gemini returned an empty response. Please try again."
        )

    return response.text


# Search related YouTube cooking videos
def search_youtube_video(query: str) -> str | None:
    api_key = get_secret("YOUTUBE_API_KEY")

    if not api_key:
        return None

    youtube = build(
        "youtube",
        "v3",
        developerKey=api_key,
        cache_discovery=False
    )

    response = youtube.search().list(
        part="snippet",
        q=f"{query} recipe",
        type="video",
        maxResults=1
    ).execute()

    items = response.get("items", [])

    if not items:
        return None

    video_id = items[0].get("id", {}).get("videoId")

    return (
        f"https://www.youtube.com/watch?v={video_id}"
        if video_id else None
    )


# Initialize database
conn = get_connection()


# Application UI
st.title("🍳 Chef-AI")
st.subheader("Your personal AI cooking assistant")

st.write(
    "Tell Chef-AI what ingredients you have, "
    "and get a recipe with step-by-step guidance."
)


# Recipe input form
with st.form("recipe_form"):

    ingredients = st.text_area(
        "What ingredients do you have?",
        placeholder="e.g. paneer, tomatoes, onion, capsicum, rice",
        height=100,
    )

    submitted = st.form_submit_button(
        "✨ Generate recipe",
        type="primary",
        use_container_width=True
    )


# Handle recipe generation
if submitted:

    if not ingredients.strip():
        st.warning("Please enter at least one ingredient.")

    else:

        with st.spinner("Chef-AI is preparing your recipe..."):

            try:
                recipe_text = generate_recipe(ingredients.strip())

                st.session_state["latest_recipe"] = recipe_text
                st.session_state["latest_ingredients"] = ingredients.strip()

                # Search YouTube video
                try:
                    st.session_state["latest_video"] = search_youtube_video(
                        ingredients.strip()
                    )

                except Exception:
                    st.session_state["latest_video"] = None

            except Exception as exc:
                st.error(f"Could not generate the recipe: {exc}")


# Display generated recipe
if st.session_state.get("latest_recipe"):

    st.divider()

    st.markdown("### 🍽️ Your recipe")

    st.markdown(st.session_state["latest_recipe"])

    video_url = st.session_state.get("latest_video")

    if video_url:

        st.link_button(
            "▶️ Watch a related YouTube video",
            video_url
        )

    elif not get_secret("YOUTUBE_API_KEY"):

        st.caption(
            "Add YOUTUBE_API_KEY in Streamlit Secrets "
            "to enable recipe video search."
        )

    else:

        st.caption(
            "No matching YouTube video was found for this search."
        )


    # Save generated recipe
    if st.button(
        "💾 Save this recipe",
        use_container_width=True
    ):

        try:
            conn.execute(
                """INSERT INTO recipes
                (ingredients, recipe, created_at)
                VALUES (?, ?, ?)""",

                (
                    st.session_state["latest_ingredients"],
                    st.session_state["latest_recipe"],
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                ),
            )

            conn.commit()

            st.success("Recipe saved!")

        except sqlite3.Error as exc:

            st.error(f"Could not save the recipe: {exc}")


# Display saved recipes
st.divider()

st.markdown("### 📚 Saved recipes")

try:

    rows = conn.execute(
        """SELECT id, ingredients, recipe, created_at
        FROM recipes
        ORDER BY id DESC"""
    ).fetchall()

    if not rows:

        st.info("You haven't saved any recipes yet.")

    else:

        for recipe_id, saved_ingredients, saved_recipe, created_at in rows:

            with st.expander(
                f"{saved_ingredients[:65]} — {created_at}"
            ):

                st.markdown(saved_recipe)

except sqlite3.Error as exc:

    st.error(f"Could not load saved recipes: {exc}")

finally:

    conn.close()


# Footer
st.caption(
    "Chef-AI • Built with Python, Streamlit, Gemini and YouTube Data API"
)
