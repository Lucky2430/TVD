from flask import Flask, render_template, request, send_file, jsonify
import yt_dlp
import os
import uuid

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'downloads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/download', methods=['POST'])
def download():
    url = request.form['url']
    if not url:
        return jsonify({'error': 'URL tidak boleh kosong!'}), 400
    
    unique_id = str(uuid.uuid4())[:8]
    ydl_opts = {
        'format': 'best[ext=mp4]/best',  # Coba MP4 dulu, fallback ke best
        'outtmpl': f'downloads/{unique_id}_%(title)s.%(ext)s',
        'quiet': False,  # Biar keluar log di console buat debug
        'verbose': True,  # Tambah detail error di console
        'extractor_retries': 3,  # Retry 3x kalau gagal extract
        'fragment_retries': 3,   # Retry buat fragment download
        # Tambah user-agent buat bypass TikTok detection
        'http_headers': {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'},
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Extract info dulu tanpa download
            info = ydl.extract_info(url, download=False)
            title = info.get('title', 'video').replace('/', '_').replace('\\', '_')  # Clean judul buat nama file
            # Predict filename beneran
            predicted_filename = ydl.prepare_filename(info)
            file_path = predicted_filename  # Ini path lengkap dengan ext asli
            
            print(f"Predicted file: {file_path}")  # Debug di console
            
            # Download sekarang
            ydl.download([url])
            
            # Cek file ada gak
            if os.path.exists(file_path):
                # Sanitize filename buat URL (ganti emoji/space kalau perlu)
                safe_filename = f"{unique_id}_{title}.{os.path.splitext(predicted_filename)[1][1:]}"
                return jsonify({
                    'success': True,
                    'title': title,
                    'download_url': f'/file/{safe_filename}'
                })
            else:
                # Scan folder buat file baru (fallback kalau predict gagal)
                files = [f for f in os.listdir('downloads') if f.startswith(unique_id)]
                if files:
                    latest_file = max(files, key=lambda f: os.path.getctime(f'downloads/{f}'))
                    file_path = f'downloads/{latest_file}'
                    safe_filename = latest_file
                    return jsonify({
                        'success': True,
                        'title': title,
                        'download_url': f'/file/{safe_filename}'
                    })
                return jsonify({'error': 'File tidak ditemukan setelah download. Cek console untuk detail.'}), 500
                
    except Exception as e:
        print(f"Full error: {str(e)}")  # Debug di console
        return jsonify({'error': f'Download gagal: {str(e)}. Coba update yt-dlp atau cek URL.'}), 500

@app.route('/file/<filename>')
def serve_file(filename):
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True, download_name=filename)
    else:
        return "File tidak ditemukan!", 404  # Lebih jelas errornya

if __name__ == '__main__':
    app.run(debug=True)