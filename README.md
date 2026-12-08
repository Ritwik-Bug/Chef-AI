# Chef-AI 🍳

A browser-based AI cooking assistant. Enter ingredients to generate a recipe with Google Gemini, find a related YouTube cooking video, and save/view recipes with SQLite.

## Features
- AI-generated recipes from ingredients
- Related YouTube video search
- Save and revisit recipes
- SQLite recipe storage

## Tech stack
Python · Streamlit · Google Gemini API (`google-genai`) · YouTube Data API v3 · SQLite

## Run locally

1. Create and activate a virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create `.streamlit/secrets.toml` using `.streamlit/secrets.toml.example` and add your own API keys.
4. Start the app:
   ```bash
   streamlit run streamlit_app.py
   ```

## Deploy on Streamlit Community Cloud

1. Push this project to a GitHub repository you control. Keep `.streamlit/secrets.toml` out of Git.
2. Visit https://share.streamlit.io/ and sign in with GitHub.
3. Choose **Create app**, select your repository and branch, and set the main file to `streamlit_app.py`.
4. In **Advanced settings → Secrets**, paste:
   ```toml
   GEMINI_API_KEY = "your-new-gemini-api-key"
   YOUTUBE_API_KEY = "your-new-youtube-api-key"
   ```
5. Deploy.

## Notes
- Never commit API keys or secrets to GitHub. If a key was previously committed, revoke/rotate it.
- The SQLite database is stored on the app's local filesystem. On hosted environments, local files may not be durable across app rebuilds or restarts. For durable multi-user storage, connect a managed database before relying on it for production data.
- Gemini and YouTube API usage may be subject to provider quotas and billing/usage limits.
