import pickle
import streamlit as st
import requests
import pandas as pd

# --- Page Configuration ---
st.set_page_config(
    page_title="Cinemagic | Smart Recommender",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- API Configuration ---
TMDB_API_KEY = "8265bd1679663a7ea12ac168da84d2e8"  # Using the key from original file

# --- Custom CSS (Glassmorphism & Netflix-inspired) ---
st.markdown("""
<style>
    /* Global Background */
    .stApp {
        background: linear-gradient(rgba(0,0,0,0.7), rgba(0,0,0,0.7)), 
                    url('https://assets.nflxext.com/ffe/siteui/vlv3/dace47b4-a5cb-4368-80fe-c26f3e77d540/f5b52435-458f-498f-9d1d-ccd4f1af9913/IN-en-20231023-popsignuptwoweeks-perspective_alpha_website_large.jpg');
        background-size: cover;
        background-attachment: fixed;
        color: white;
    }

    /* Typography */
    @import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Montserrat:wght@300;400;600;700&display=swap');
    
    h1, h2, h3 {
        font-family: 'Bebas Neue', sans-serif !important;
        letter-spacing: 2px;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.8);
    }
    
    body, p, div, span {
        font-family: 'Montserrat', sans-serif;
    }

    /* Glassmorphism Sidebar */
    [data-testid="stSidebar"] {
        background-color: rgba(0, 0, 0, 0.6);
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }

    /* Custom Selectbox */
    .stSelectbox div[data-baseweb="select"] > div {
        background-color: rgba(0, 0, 0, 0.6) !important;
        color: white !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 8px !important;
    }
    
    /* Buttons */
    .stButton>button {
        background: linear-gradient(45deg, #E50914, #B20710) !important;
        color: white !important;
        border: none !important;
        border-radius: 50px !important;
        padding: 0.8rem 2rem !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: 1px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0 4px 15px rgba(229, 9, 20, 0.6);
    }

    /* Hero Section Card */
    .hero-card {
        background: rgba(20, 20, 20, 0.8);
        border-radius: 16px;
        padding: 2rem;
        margin-bottom: 2rem;
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.5);
        display: flex;
        gap: 2rem;
    }

    /* Movie Poster Card */
    .movie-card {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 10px;
        transition: transform 0.3s ease;
        border: 1px solid rgba(255, 255, 255, 0.05);
        text-align: center;
        height: 100%;
    }
    
    .movie-card:hover {
        transform: translateY(-10px);
        background: rgba(255, 255, 255, 0.1);
        border-color: rgba(229, 9, 20, 0.5);
    }

    .movie-title {
        font-weight: 600;
        margin-top: 10px;
        font-size: 0.9rem;
        color: #e0e0e0;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    .rating-badge {
        background-color: #46d369;
        color: black;
        padding: 2px 6px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 0.8rem;
    }

    /* Hide Default Elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# --- Helper Functions ---

@st.cache_data
def load_data():
    try:
        movies_list = pickle.load(open('movie_list.pkl', 'rb'))
        similarity_matrix = pickle.load(open('similarity.pkl', 'rb'))
        return movies_list, similarity_matrix
    except FileNotFoundError:
        try:
            # Fallback for folder structure
            movies_list = pickle.load(open('data/movie_list.pkl', 'rb'))
            similarity_matrix = pickle.load(open('data/similarity.pkl', 'rb'))
            return movies_list, similarity_matrix
        except:
            return None, None

def fetch_details(movie_id):
    """Fetch structured movie details"""
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={TMDB_API_KEY}&language=en-US"
    try:
        data = requests.get(url).json()
        poster_path = data.get('poster_path')
        backdrop_path = data.get('backdrop_path')
        
        poster_url = f"https://image.tmdb.org/t/p/w500/{poster_path}" if poster_path else "https://via.placeholder.com/500x750?text=No+Poster"
        backdrop_url = f"https://image.tmdb.org/t/p/original/{backdrop_path}" if backdrop_path else None
        
        details = {
            'title': data.get('title'),
            'overview': data.get('overview', 'No overview available.'),
            'rating': round(data.get('vote_average', 0), 1),
            'release_date': data.get('release_date', 'N/A'),
            'runtime': data.get('runtime', 0),
            'genres': [g['name'] for g in data.get('genres', [])][:3],
            'poster': poster_url,
            'backdrop': backdrop_url
        }
        return details
    except:
        return None



def get_recommendations(movie_title, movies_df, similarity_matrix):
    try:
        movie_index = movies_df[movies_df['title'] == movie_title].index[0]
        distances = similarity_matrix[movie_index]
        movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]
        
        recommended_movies = []
        for i in movies_list:
            movie_id = movies_df.iloc[i[0]].movie_id
            # We fetch ID and Title here, details will be fetched in the UI loop for performance
            recommended_movies.append({
                'id': movie_id,
                'title': movies_df.iloc[i[0]].title
            })
        return recommended_movies
    except IndexError:
        return []

# --- Main App ---

movies, similarity = load_data()

if movies is None:
    st.error("Error: Model files not found. Please ensure 'movie_list.pkl' and 'similarity.pkl' are present.")
else:
    # 1. Header / Welcome
    if 'show_recommendations' not in st.session_state:
        st.session_state.show_recommendations = False

    if not st.session_state.show_recommendations:
        st.markdown("<br><br><br>", unsafe_allow_html=True)
        st.markdown(f"<h1 style='text-align: center; font-size: 5rem; color: #E50914;'>CINEMAGIC</h1>", unsafe_allow_html=True)
        st.markdown(f"<h3 style='text-align: center;'>Unlimited Movie Recommendations</h3>", unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Search Controls on Main Page
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            selected_movie = st.selectbox(
                "Select a movie you love:",
                movies['title'].values
            )
            
            # Center button
            st.markdown("<div style='text-align: center; margin-top: 20px;'>", unsafe_allow_html=True)
            if st.button("Get Recommendations"):
                st.session_state.selected_movie = selected_movie
                st.session_state.show_recommendations = True
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)
    
    else:
        # User has selected a movie
        
        # Add a "Back" button to search again
        if st.button("← Back to Search"):
            st.session_state.show_recommendations = False
            st.rerun()
            
        current_movie_name = st.session_state.selected_movie
        movie_row = movies[movies['title'] == current_movie_name]
        
        if not movie_row.empty:
            movie_id = movie_row.iloc[0].movie_id
            details = fetch_details(movie_id)

            if details:
                # Hero Section
                st.markdown(f"""
                <div style="
                    padding: 30px;
                    border-radius: 20px;
                    background: linear-gradient(90deg, rgba(0,0,0,0.9) 0%, rgba(0,0,0,0.6) 100%), url('{details['backdrop']}');
                    background-size: cover;
                    background-position: center;
                    border: 1px solid rgba(255,255,255,0.1);
                    margin-bottom: 30px;
                    box-shadow: 0 10px 40px rgba(0,0,0,0.5);
                ">
                    <div style="display: flex; gap: 30px; align-items: center; flex-wrap: wrap;">
                        <img src="{details['poster']}" style="width: 200px; border-radius: 10px; box-shadow: 0 5px 15px rgba(0,0,0,0.5);">
                        <div style="flex: 1; min-width: 300px;">
                            <h1 style="color: white; margin-bottom: 5px;">{details['title']}</h1>
                            <div style="display: flex; gap: 15px; margin-bottom: 20px; font-size: 0.9rem; flex-wrap: wrap;">
                                <span style="background: #46d369; color: black; padding: 2px 8px; border-radius: 4px; font-weight: bold;">{details['rating']} Imdb</span>
                                <span>{details['release_date']}</span>
                                <span>{details['runtime']} min</span>
                                <span>{' • '.join(details['genres'])}</span>
                            </div>
                            <p style="font-size: 1.1rem; line-height: 1.6; color: #a3a3a3;">{details['overview']}</p>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
            # Recommendations Section
            st.markdown("<h3 style='margin-top: 40px; margin-bottom: 20px; border-left: 5px solid #E50914; padding-left: 15px;'>More Like This</h3>", unsafe_allow_html=True)
            
            recommendations = get_recommendations(current_movie_name, movies, similarity)
            
            if recommendations:
                cols = st.columns(5)
                for idx, rec in enumerate(recommendations):
                    with cols[idx]:
                        rec_details = fetch_details(rec['id'])
                        if rec_details:
                            st.markdown(f"""
                            <div class="movie-card">
                                <img src="{rec_details['poster']}" style="width: 100%; border-radius: 8px;">
                                <div class="movie-title">{rec['title']}</div>
                                <div style="color: #666; font-size: 0.8rem; margin-top: 5px;">
                                    ⭐ {rec_details['rating']}
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.write(rec['title'])
