from flask import Flask, render_template, request, send_file, jsonify
import yt_dlp
import os
import uuid  # Buat nama file unik

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'downloads'  # Folder buat simpan video

# Pastikan folder downloads ada
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/download', methods=['POST'])
def download():
    url = request.form['url']
    if not url:
        return jsonify({'error': 'URL tidak boleh kosong!'}), 400
    
    try:
        # Generate nama file unik
        unique_id = str(uuid.uuid4())[:8]
        
        ydl_opts = {
            'format': 'best[ext=mp4]',
            'outtmpl': f'downloads/{unique_id}_%(title)s.%(ext)s',
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get('title', 'video')
            file_path = f"downloads/{unique_id}_{title}.mp4"  # Asumsi MP4
            
            # Cek apakah file ada
            if os.path.exists(file_path):
                return jsonify({
                    'success': True,
                    'title': title,
                    'download_url': f'/file/{unique_id}_{title}.mp4'
                })
            else:
                return jsonify({'error': 'Download gagal, coba lagi.'}), 500
                
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/file/<filename>')
def serve_file(filename):
    return send_file(os.path.join(app.config['UPLOAD_FOLDER'], filename), as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)