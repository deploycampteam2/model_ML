from flask import Flask, request, jsonify
import pandas as pd
import numpy as np
import pickle
import os

app = Flask(__name__)

ARTIFACT_PATH = "recommendation_artifacts_optimal.pkl"

try:
    with open(ARTIFACT_PATH, "rb") as f:
        artifacts = pickle.load(f)
    print("✅ Artefak model berhasil dimuat.")
except FileNotFoundError:
    print(f"❌ ERROR: File '{ARTIFACT_PATH}' tidak ditemukan.")
    artifacts = None

# Unpack artefak ke variabel global untuk akses mudah
if artifacts:
    ltr_model = artifacts["ltr_model"]
    encoders = artifacts["encoders"]
    X_full = artifacts["X_full"]
    all_users = list(artifacts["all_users"])
    places_df = artifacts["places_df"]
    users_df = artifacts["users_df"]
    all_places_list = list(places_df['Place_Id'])
    num_places = len(all_places_list)

# --- 3. Definisikan Endpoint API ---

@app.route('/')
def home():
    return "API Sistem Rekomendasi Wisata Aktif!"

# --- Endpoint untuk pengguna lama (dipersonalisasi) ---
@app.route('/recommend/user', methods=['POST'])
def recommend_for_existing_user():
    if not artifacts:
        return jsonify({"error": "Model tidak berhasil dimuat."}), 500

    data = request.get_json()
    if not data or 'user_id' not in data:
        return jsonify({"error": "Payload harus menyertakan 'user_id'."}), 400

    # Ambil parameter dari request body
    user_id = data.get('user_id')
    user_location = data.get('user_location')
    min_rating = data.get('min_rating')
    price_cat = data.get('price_cat')
    category_name = data.get('category_name')
    top_n = data.get('top_n', 10)

    # Logika filtering dan ranking
    candidate_places = places_df.copy()
    if user_location:
        candidate_places = candidate_places[candidate_places['City_name'] == user_location]
    if min_rating:
        candidate_places = candidate_places[candidate_places['Rating'] >= float(min_rating)]
    if price_cat:
        candidate_places = candidate_places[candidate_places['price_category'] == price_cat]
    if category_name:
        candidate_places = candidate_places[candidate_places['Category_name'] == category_name]

    if candidate_places.empty:
        return jsonify([])

    candidate_ids = candidate_places['Place_Id'].unique()
    
    try:
        user_id_typed = type(all_users[0])(user_id)
        user_idx = all_users.index(user_id_typed)
    except (ValueError, TypeError):
        return jsonify({"error": f"User ID '{user_id}' tidak ditemukan."}), 404

    start_idx = user_idx * num_places
    end_idx = start_idx + num_places
    user_scores = ltr_model.predict(X_full[start_idx:end_idx])

    scores_df = pd.DataFrame({'Place_Id': all_places_list, 'score': user_scores})
    filtered_scores = scores_df[scores_df['Place_Id'].isin(candidate_ids)]
    
    top_recs = filtered_scores.sort_values('score', ascending=False).head(top_n)
    result = top_recs.merge(places_df, on='Place_Id')

    output_cols = ['Place_Name', 'Category_name', 'City_name', 'price_category', 'Rating', 'score']
    return jsonify(result[output_cols].to_dict(orient='records'))

# --- Endpoint untuk pengguna baru (cold start) ---
@app.route('/recommend/new_user', methods=['POST'])
def recommend_for_new():
    if not artifacts:
        return jsonify({"error": "Model tidak berhasil dimuat."}), 500
        
    data = request.get_json()
    
    user_location = data.get('user_location')
    min_rating = data.get('min_rating')
    price_cat = data.get('price_cat')
    category_name = data.get('category_name')
    top_n = data.get('top_n', 5)
    
    candidate_places = places_df.copy()
    if user_location:
        candidate_places = candidate_places[candidate_places['City_name'] == user_location]
    if min_rating:
        candidate_places = candidate_places[candidate_places['Rating'] >= float(min_rating)]
    if price_cat:
        candidate_places = candidate_places[candidate_places['price_category'] == price_cat]
    if category_name:
        candidate_places = candidate_places[candidate_places['Category_name'] == category_name]

    if candidate_places.empty:
        return jsonify([])

    top_recs = candidate_places.sort_values('Rating', ascending=False).head(top_n)
    
    output_cols = ['Place_Name', 'Category_name', 'City_name', 'price_category', 'Rating']
    return jsonify(top_recs[output_cols].to_dict(orient='records'))

# --- 4. Jalankan Aplikasi ---
if __name__ == '__main__':
    # host='0.0.0.0' agar bisa diakses dari luar container Docker
    # debug=False untuk lingkungan produksi
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)