import pickle
import pandas as pd
import sys

# Set display options to avoid truncation
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

try:
    movies = pickle.load(open('data/movie_list.pkl','rb'))
except:
    try:
        movies = pickle.load(open('movie_list.pkl','rb'))
    except Exception as e:
        print(f"Error loading pickle: {e}")
        sys.exit(1)

print("--- COLUMNS ---")
for col in movies.columns:
    print(col)

print("\n--- FIRST ROW ---")
print(movies.iloc[0])
