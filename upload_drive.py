import argparse
from pathlib import Path

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

from auth_drive import authenticate_drive


def upload_photo(file_path):
    """Unggah satu foto JPEG dan kembalikan ID berkas, atau None jika gagal."""
    try:
        photo_path = Path(file_path)
        if not photo_path.is_file():
            print(f"File foto tidak ditemukan atau bukan file: {photo_path}")
            return None

        credentials = authenticate_drive()
        if credentials is None:
            print("Upload dibatalkan karena autentikasi gagal.")
            return None

        with build("drive", "v3", credentials=credentials) as service:
            media = MediaFileUpload(str(photo_path), mimetype="image/jpeg")
            try:
                result = service.files().create(
                    body={"name": photo_path.name},
                    media_body=media,
                    fields="id,name",
                ).execute()
            finally:
                media.stream().close()

        print(f"Upload berhasil. Nama file: {result['name']}")
        print(f"ID file Google Drive: {result['id']}")
        return result["id"]

    except FileNotFoundError:
        print("Upload gagal: file lokal tidak ditemukan.")
    except PermissionError:
        print("Upload gagal: tidak ada izin membaca file lokal.")
    except HttpError:
        print("Upload gagal: Google Drive API menolak permintaan. Periksa izin dan konfigurasi API.")
    except Exception:
        # Jangan tampilkan detail exception yang mungkin memuat data rahasia.
        print("Upload gagal. Periksa file lokal dan koneksi internet.")

    return None


def main():
    parser = argparse.ArgumentParser(description="Unggah satu foto JPEG ke Google Drive.")
    parser.add_argument("file_path", help="Path file foto JPEG yang akan diunggah")
    args = parser.parse_args()
    return 0 if upload_photo(args.file_path) is not None else 1


if __name__ == "__main__":
    raise SystemExit(main())
