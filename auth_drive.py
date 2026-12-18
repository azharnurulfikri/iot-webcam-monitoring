from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow


SCOPES = ["https://www.googleapis.com/auth/drive.file"]
PROJECT_DIR = Path(__file__).resolve().parent
CREDENTIALS_PATH = PROJECT_DIR / "credentials" / "credentials.json"
TOKEN_PATH = PROJECT_DIR / "token.json"


def authenticate_drive():
    """Kembalikan kredensial Google Drive, atau None jika autentikasi gagal."""
    try:
        credentials = None

        if TOKEN_PATH.is_file():
            credentials = Credentials.from_authorized_user_file(
                str(TOKEN_PATH), SCOPES
            )

        if credentials and credentials.valid:
            print("Autentikasi berhasil menggunakan token yang masih valid.")
            return credentials

        if credentials and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
            print("Token autentikasi berhasil diperbarui.")
        else:
            if not CREDENTIALS_PATH.is_file():
                print("File credentials/credentials.json tidak ditemukan.")
                print("Letakkan file OAuth Desktop Application di lokasi tersebut.")
                return None

            print("Membuka browser untuk autentikasi Google Drive.")
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_PATH), SCOPES
            )
            credentials = flow.run_local_server(port=0)

        if not credentials.valid:
            print("Autentikasi gagal: kredensial yang diperoleh tidak valid.")
            return None

        TOKEN_PATH.write_text(credentials.to_json(), encoding="utf-8")
        print("Autentikasi Google Drive berhasil. Token disimpan ke token.json.")
        return credentials

    except FileNotFoundError:
        print("Autentikasi gagal: file autentikasi tidak ditemukan.")
    except PermissionError:
        print("Autentikasi gagal: tidak ada izin membaca kredensial atau menyimpan token.")
    except Exception:
        # Jangan cetak detail exception karena dapat memuat informasi rahasia.
        print("Autentikasi gagal. Periksa koneksi internet, konfigurasi OAuth, dan token.json.")

    return None


if __name__ == "__main__":
    authenticate_drive()
