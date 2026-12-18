from datetime import datetime
from pathlib import Path

import cv2


def main():
    cap = None

    try:
        # Simpan gambar di samping file ini, meskipun lokasi terminal berbeda.
        captures_dir = Path(__file__).resolve().parent / "captures"
        captures_dir.mkdir(parents=True, exist_ok=True)

        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("Webcam tidak terdeteksi atau tidak dapat dibuka.")
            print("Periksa izin kamera Windows dan tutup aplikasi lain yang memakai kamera.")
            return

        print("Webcam berhasil dibuka.")
        print("Klik jendela preview, lalu tekan S untuk menyimpan gambar atau Q untuk keluar.")

        while True:
            success, frame = cap.read()
            if not success or frame is None:
                print("Gagal membaca gambar dari webcam. Program dihentikan.")
                break

            cv2.imshow("Uji Webcam - S: Simpan | Q: Keluar", frame)
            key = cv2.waitKey(1) & 0xFF

            if key in (ord("s"), ord("S")):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                image_path = captures_dir / f"webcam_{timestamp}.jpg"

                if cv2.imwrite(str(image_path), frame):
                    print(f"Gambar berhasil disimpan: {image_path}")
                else:
                    print(f"Gagal menyimpan gambar: {image_path}")

            elif key in (ord("q"), ord("Q")):
                print("Preview ditutup.")
                break

    except (cv2.error, OSError) as error:
        print(f"Terjadi error saat mengakses webcam atau menyimpan gambar: {error}")
    except KeyboardInterrupt:
        print("\nProgram dihentikan oleh pengguna.")
    finally:
        if cap is not None:
            cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
