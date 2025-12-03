import yt_dlp
import sys

def download_tiktok_video(url):
    # Opsi untuk download video berkualitas terbaik, tanpa audio terpisah
    ydl_opts = {
        'format': 'best[ext=mp4]',  # Prioritaskan MP4
        'outtmpl': '%(title)s.%(ext)s',  # Nama file: judul video + ekstensi
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Info video (opsional, buat cek)
            info = ydl.extract_info(url, download=False)
            print(f"Judul: {info.get('title', 'Unknown')}")
            print(f"Durasi: {info.get('duration', 'Unknown')} detik")
            
            # Download
            ydl.download([url])
            print("Download selesai! Cek file di folder ini.")
    except Exception as e:
        print(f"Error: {str(e)}")
        print("Pastikan URL TikTok valid dan kamu punya koneksi internet.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        url = input("Masukkan URL video TikTok: ")
    
    download_tiktok_video(url)