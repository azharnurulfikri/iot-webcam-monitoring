"""Monitoring webcam: simpan foto lokal dan unggah ke Google Drive."""

import time
from datetime import datetime
from pathlib import Path

import cv2

from auth_drive import authenticate_drive
from upload_drive import upload_photo


CAPTURE_DIR = Path(__file__).resolve().parent / "captures"
INTERVAL_SECONDS = 300


def main():
    camera = None

    try:
        print("Mengautentikasi Google Drive...")
        credentials = authenticate_drive()
        if credentials is None:
            print("Autentikasi gagal. Program dihentikan sebelum membuka webcam.")
            return

        CAPTURE_DIR.mkdir(parents=True, exist_ok=True)

        camera = cv2.VideoCapture(0)
        if not camera.isOpened():
            print("Error: webcam index 0 tidak dapat diakses.")
            return

        print("Webcam siap. Tekan Ctrl+C untuk menghentikan program.")

        while True:
            # Foto pertama langsung diambil, tanpa menunggu interval awal.
            success, frame = camera.read()
            if not success or frame is None:
                print("Error: pengambilan foto dari webcam gagal. Program dihentikan.")
                break

            captured_at = datetime.now()
            filename = captured_at.strftime("webcam_%Y%m%d_%H%M%S_%f.jpg")
            filepath = CAPTURE_DIR / filename
            print(f"\nWaktu pengambilan: {captured_at:%Y-%m-%d %H:%M:%S.%f}")
            print(f"Nama file: {filename}")

            try:
                saved = cv2.imwrite(str(filepath), frame)
            except (cv2.error, OSError) as error:
                saved = False
                print(f"Penyimpanan lokal gagal ({type(error).__name__}).")

            if saved:
                print(f"Penyimpanan lokal berhasil: {filepath}")
                # Gunakan mekanisme upload yang sama dengan upload_drive.py.
                try:
                    file_id = upload_photo(filepath)
                except Exception as error:
                    # Pertahankan siklus meskipun helper mengalami error tak terduga.
                    print(f"Upload Google Drive gagal ({type(error).__name__}).")
                    file_id = None

                if file_id is None:
                    print("Foto lokal tetap disimpan. Siklus berikutnya akan dilanjutkan.")
            else:
                print("Status lokal: foto gagal disimpan. Periksa ruang disk dan izin folder captures.")
                print("Upload dilewati karena penyimpanan lokal gagal.")

            print("Menunggu 300 detik sebelum pengambilan berikutnya...")
            time.sleep(INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print("\nProgram dihentikan oleh pengguna.")
    except Exception as error:
        # Hanya jenis error ditampilkan, tanpa token atau detail kredensial.
        print(f"Program gagal ({type(error).__name__}). Periksa autentikasi, kamera, dan izin folder.")
    finally:
        if camera is not None:
            camera.release()
            print("Webcam telah dilepaskan.")


if __name__ == "__main__":
    main()
