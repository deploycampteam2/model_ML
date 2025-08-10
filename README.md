<div align = "center">
Sistem Rekomendasi Hybrid Learning To Rank
</div>

## 📖: Latar Belakang
Sistem rekomendasi digunakan untuk pengguna yang menemui kesulitan dalam memilih tempat yang sesuai dengan preferensi dan kebutuhan mereka. Sistem rekomendasi dibangun untuk mengatasi masalah tersebut dengan menyediakan rekomendasi yang dipersonalisasi dan relevan berdasarkan berbagai faktor, seperti selera pengguna, demografi, dan karateristik tempat wisata.

## 📳: Pendekatan Model
Model yang digunakan dalam sistem rekomendasi ini menggunakan pendekatan Hybrid antara Learning to Rank (LTR) dengan LightGBM(LGBMRanker) untuk menghasilkan peringkat akhir yang paling optimal. Model hybrid digunakan karena model tunggal memiliki kelamahan. Model berbasis content-based hanya bisa memberikan fitur yang serupa tanpa memikirkan preferensi user dan model collaborative filtering tidak bisa memberikan rekomendasi berdasarkan konten sehingga pendekatan secara hybrid merupakan pilihan yang tepat untuk membuat model sistem rekomendasi yang kekar / robust.

## Urutan Model:
1. Data Processing:
   - bin /mapping : Mengubah kolom price menjadi 3 kategori
   - LabelEncoding : Mengubah kolom category dan city menjadi desimal o dan 1 
   - Feauture Selection : Melihat fitur apa saja yang paling berpengaruh
    
2. Feauture engineering:
   - Cosine similiarity : Digunakan pada content-based yang menghasilkan fitur content_score dan collaborative filtering pada fitur user_cf_score dan item_cf_score
   - NDCG : Evaluasi kulaitas Ranking
  
3. Hyperparameter Tuning
   - Untuk menentukan konfigurasi model terbaik, Menggunakan RandomsearchCV dengan Cross-validation 5
   - Parameter terbaik dipilih berdasarkan rata-rata skor NDCG

4. Pelatihan Model Final
   - Model LGBMRamker dibuat menggunakan parameter yang telah digunakan sehingga menghasilkan model final yang optimum

5. Evaluasi Model
   - Menggunakan NCDG yang memberikan skor tinggi jika item yang paling relevan (yang diberi rating tinggi oleh pengguna) berada di posisi teratas dalam daftar rekomendasi, dan memberikan penalti      jika item relevan berada di posisi bawah. Ini secara akurat mengukur kualitas pengalaman pengguna akhir.

  ## 🛰️: Fitur yang digunakan
1. Fitur Interaksi : Fitur dimana user harus memberi input
   - content_score: Kemiripan antara profil selera pengguna dengan konten tempat wisata.
   - user_cf_score: Skor prediksi berdasarkan pengguna lain yang mirip.
   - item_cf_score: Skor prediksi berdasarkan tempat lain yang disukai pengguna.
   - age_price_interaction: Fitur buatan yang mengukur kecocokan antara usia pengguna dan kategori harga tempat wisata.
    
2. Fitur Pengguna:
   - Age: Usia pengguna.

3. Fitur Tempat Wisata:
   - Rating: Rating rata-rata tempat wisata.
   - Price: Harga tiket masuk.
   - Category: Kategori tempat wisata (sudah di-encode).
   - City: Kota tempat wisata (sudah di-encode).
     

