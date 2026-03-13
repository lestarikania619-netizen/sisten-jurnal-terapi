from flask import Flask, render_template, request
from google import genai
import re

app = Flask(__name__)

# --- KONFIGURASI AI ---
# Mengambil kunci dari brankas rahasia server internet
API_KEY = os.environ.get("AIzaSyAfQFvrrA03I2J_Fyx7dxbGC2X9H_lq7s8")
client = genai.Client(api_key=API_KEY)

@app.route('/')
def beranda():
    return render_template('index.html')

@app.route('/proses-jurnal', methods=['POST'])
def proses_jurnal():
    # Menangkap teks jurnal dan fokus dari form
    teks_jurnal = request.form.get('teks_jurnal', '')
    fokus = request.form.get('fokus_rangkuman', 'Pemulihan Cedera')
    
    # Rekayasa Prompt: Mengubah AI menjadi Asisten Terapis
    prompt = f"""
    Anda adalah seorang Dokter Spesialis Kedokteran Olahraga, Fisioterapis, dan Ahli Terapi Alternatif yang sangat berpengalaman.
    Tugas Anda adalah membaca teks jurnal medis/penelitian berikut dan mengekstrak poin-poin praktisnya untuk diterapkan oleh guru olahraga, pelatih, atau praktisi terapi di lapangan.

    TEKS JURNAL:
    "{teks_jurnal}"

    FOKUS EKSTRAKSI: {fokus}

    ATURAN FORMAT (SANGAT PENTING):
    - Berikan output dalam format HTML murni yang bersih, tanpa awalan ```html atau akhiran ```.
    - Gunakan bahasa Indonesia yang profesional namun mudah dipahami (hindari jargon medis yang terlalu kaku, atau berikan penjelasan singkat di dalam kurung jika harus menggunakan jargon).

    SUSUN KONTEN DENGAN STRUKTUR BERIKUT:
    
    <div style="background-color: #ecfdf5; border-left: 5px solid #10b981; padding: 15px; margin-bottom: 20px; border-radius: 0 8px 8px 0;">
        <h2 style="color: #047857; margin-top: 0;">🩺 Kesimpulan Utama Penelitian</h2>
        (Tuliskan 2-3 kalimat ringkasan temuan paling penting dari jurnal ini).
    </div>

    <h3 style="color: #1e3a8a; border-bottom: 2px solid #bfdbfe; padding-bottom: 5px;">📋 Protokol & Tindakan Praktis</h3>
    (SANGAT PENTING: Ekstrak metode pengobatannya. Buatkan TABEL BORDER="1" yang berisi rincian tindakan. Misalnya: Jika ini jurnal tentang terapi fisik atau bekam, sebutkan Titik Lokasi, Durasi Tindakan, Frekuensi, dan Alat yang digunakan).

    <h3 style="color: #1e3a8a; border-bottom: 2px solid #bfdbfe; padding-bottom: 5px; margin-top: 25px;">⚠️ Indikasi & Peringatan</h3>
    (Gunakan format list <ol> atau <ul> untuk menyebutkan kondisi ideal penerapan terapi ini, dan siapa saja yang TIDAK BOLEH menerima terapi ini berdasarkan jurnal).

    <div style="background-color: #eff6ff; border: 1px solid #bfdbfe; padding: 15px; margin-top: 25px; border-radius: 8px;">
        <h3 style="color: #1d4ed8; margin-top: 0;">💡 Rekomendasi untuk Guru / Praktisi Lapangan</h3>
        (Tuliskan 2 paragraf naratif tentang bagaimana guru atau pelatih bisa mengaplikasikan ilmu dari jurnal ini di sekolah atau klinik mereka).
    </div>
    """

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        hasil_ekstraksi = response.text
        
        # Pembersih Markdown (Sama seperti sebelumnya)
        hasil_ekstraksi = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', hasil_ekstraksi)
        hasil_ekstraksi = re.sub(r'(?<!<)\*(?!\s)(.*?)(?<!\s)\*(?!>)', r'<i>\1</i>', hasil_ekstraksi)
        hasil_ekstraksi = hasil_ekstraksi.replace('```html', '').replace('```', '')

        return render_template('hasil.html', konten_hasil=hasil_ekstraksi)
    
    except Exception as e:
        return f"Terjadi kesalahan: {str(e)}"

if __name__ == '__main__':
    app.run(debug=True, port=5001) # Menggunakan port 5001 agar tidak bentrok jika web RPM masih menyala