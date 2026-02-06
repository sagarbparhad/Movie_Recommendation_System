import streamlit as st
import pickle
import pandas as pd
import requests

# ---------------------------------------------------
# Page config
# ---------------------------------------------------
st.set_page_config(
    page_title="Movie Recommender",
    page_icon="🎬",
    layout="wide"
)

# ---------------------------------------------------
# Custom CSS
# ---------------------------------------------------
st.markdown("""
    <style>
    .main {
        background-color: #0f0f0f;
        color: #ffffff;
    }
    .stButton button {
        background-color: #000000;
        color: white;
        font-weight: 600;
        border-radius: 30px;
        padding: 12px 26px;
        font-size: 15px;
    }
    .stTextInput input, .stSelectbox select {
        background-color: #333333;
        color: white;
    }
    .movie-card {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 10px rgba(0,0,0,0.6);
        padding: 6px;
        transition: 0.3s;
        text-align: center;
    }
    .movie-card:hover {
        transform: scale(1.05);
    }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------
# Load Data
# ---------------------------------------------------
@st.cache_data
def load_movies():
    movies_dict = pickle.load(open("movies.pkl", "rb"))
    similarity = pickle.load(open("similarity.pkl", "rb"))
    movies = pd.DataFrame(movies_dict)
    return movies, similarity

movies, similarity = load_movies()

# ---------------------------------------------------
# Fetch Poster (SAFE)
# ---------------------------------------------------
@st.cache_data(show_spinner=False)
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}"
    params = {
        "api_key": "838d12f995d31e218770f3eecaebb087",
        "language": "en-US"
    }

    try:
        response = requests.get(url, params=params, timeout=5)

        if response.status_code != 200:
            return "https://via.placeholder.com/500x750?text=No+Poster"

        data = response.json()
        poster_path = data.get("poster_path")

        if poster_path:
            return "https://image.tmdb.org/t/p/w500" + poster_path
        else:
            return "https://via.placeholder.com/500x750?text=No+Poster"

    except requests.exceptions.RequestException:
        return "https://via.placeholder.com/500x750?text=Network+Error"

# ---------------------------------------------------
# Recommendation Logic
# ---------------------------------------------------
def recommend(movie):
    index = movies[movies["title"] == movie].index[0]
    distances = similarity[index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    names = []
    posters = []

    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        names.append(movies.iloc[i[0]].title)
        posters.append(fetch_poster(movie_id))

    return names, posters

# ---------------------------------------------------
# Session State
# ---------------------------------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ---------------------------------------------------
# Login Function
# ---------------------------------------------------
def login(username, password):
    if username == "admin" and password == "password":
        st.session_state.logged_in = True
    else:
        st.error("❌ Invalid username or password")

# ---------------------------------------------------
# Login Page
# ---------------------------------------------------
if not st.session_state.logged_in:

    st.title("🎥 Movie Recommender Login")
    st.write("Login to continue")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        login(username, password)

# ---------------------------------------------------
# Main App
# ---------------------------------------------------
else:

    st.title("🎬 Movie Recommender System")
    st.write("Select a movie and get recommendations")

    selected_movie = st.selectbox(
        "Choose a movie",
        movies["title"].values
    )

    if st.button("Recommend"):
        names, posters = recommend(selected_movie)

        cols = st.columns(5)
        for i in range(5):
            with cols[i]:
                st.markdown(
                    f"""
                    <div class="movie-card">
                        <img src="{posters[i]}" width="100%">
                        <p>{names[i]}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    st.markdown("---")
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()
