import pickle
import time
import requests
import os

print("Starting debug script...")

# 1. Test Pickle Loading
print("Testing pickle loading...")
start_time = time.time()
try:
    if os.path.exists('movie_list.pkl'):
        print("Found movie_list.pkl")
        pickle.load(open('movie_list.pkl', 'rb'))
        print(f"Loaded movie_list.pkl in {time.time() - start_time:.2f}s")
    else:
        print("movie_list.pkl not found in current directory")
        
    start_time = time.time()
    if os.path.exists('similarity.pkl'):
        print("Found similarity.pkl")
        pickle.load(open('similarity.pkl', 'rb'))
        print(f"Loaded similarity.pkl in {time.time() - start_time:.2f}s")
    else:
        print("similarity.pkl not found")

except Exception as e:
    print(f"Error loading pickles: {e}")

# 2. Test API Connectivity
print("\nTesting API connectivity...")
TMDB_API_KEY = "8265bd1679663a7ea12ac168da84d2e8"
movie_id = 550 # Fight Club
url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={TMDB_API_KEY}&language=en-US"

start_time = time.time()
try:
    print(f"Requesting {url}...")
    response = requests.get(url, timeout=5)
    print(f"Response status: {response.status_code}")
    print(f"API call took {time.time() - start_time:.2f}s")
except Exception as e:
    print(f"API Error: {e}")

print("\nDebug complete.")
