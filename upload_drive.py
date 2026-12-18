import argparse
import json
from pathlib import Path

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

from auth_drive import authenticate_drive


DRIVE_FOLDER_NAME = "IoT Webcam Monitoring"

# Hanya pesan API yang diketahui aman boleh dicetak secara utuh.
SAFE_API_MESSAGES = {
    "Internal Error",
    "Backend Error",
    "Bad Request",
    "Invalid Credentials",
    "Insufficient Permission",
    "Insufficient permissions",
    "Request had insufficient authentication scopes.",
    "Rate Limit Exceeded",
    "User Rate Limit Exceeded",
    "Quota exceeded",
    "The user has exceeded their Drive storage quota.",
    "Service Unavailable",
}
SAFE_API_REASONS = {
    "authError", "backendError", "badRequest", "dailyLimitExceeded",
    "forbidden", "insufficientPermissions", "invalid", "notFound",
    "rateLimitExceeded", "storageQuotaExceeded", "userRateLimitExceeded",
}


def report_error(error, stage, cleanup=False):
    """Laporkan kelas dan tahap tanpa mencetak exception atau respons mentah."""
    label = "Peringatan cleanup" if cleanup else "Upload gagal"
    print(f"{label} pada tahap {stage}: {type(error).__name__}")
    if not isinstance(error, HttpError):
        return

    # Jangan cetak URL request, headers, credentials, atau seluruh error.content.
    status = getattr(getattr(error, "resp", None), "status", None)
    if isinstance(status, int) and not isinstance(status, bool):
        print(f"Status HTTP: {status}")
    else:
        print("Status HTTP: tidak tersedia")

    try:
        payload = json.loads(error.content)
        api_error = payload.get("error", {}) if isinstance(payload, dict) else {}
        if not isinstance(api_error, dict):
            api_error = {}
        message = api_error.get("message")
        if isinstance(message, str) and message in SAFE_API_MESSAGES:
            print(f"Pesan API: {message}")
        else:
            # Pesan dinamis bisa mengandung email, ID, path, atau token.
            print("Pesan API: [disaring karena belum termasuk pesan aman]")

        details = api_error.get("errors", [])
        if isinstance(details, list):
            reasons = {
                item.get("reason") for item in details
                if isinstance(item, dict)
                and isinstance(item.get("reason"), str)
                and item["reason"] in SAFE_API_REASONS
            }
            if reasons:
                print("Alasan API: " + ", ".join(sorted(reasons)))
    except Exception:
        print("Detail API tidak dapat dibaca dengan aman.")


def get_or_create_folder(service, report_stage=None):
    """Cari seluruh halaman sebelum membuat folder tujuan di root My Drive."""
    folder_name = DRIVE_FOLDER_NAME.replace("\\", "\\\\").replace("'", "\\'")
    query = (
        f"name = '{folder_name}' "
        "and mimeType = 'application/vnd.google-apps.folder' "
        "and 'root' in parents and trashed = false"
    )
    page_token = None

    while True:
        if report_stage is not None:
            report_stage("Mencari folder Google Drive")
        response = service.files().list(
            q=query,
            spaces="drive",
            corpora="user",
            orderBy="createdTime",
            pageSize=100,
            pageToken=page_token,
            fields="nextPageToken,files(id),incompleteSearch",
        ).execute()
        if response.get("incompleteSearch"):
            print("Pencarian belum lengkap; folder baru tidak dibuat.")
            raise RuntimeError("Pencarian folder belum lengkap; pembuatan folder dibatalkan.")

        folders = response.get("files", [])
        if folders:
            return folders[0]["id"]

        page_token = response.get("nextPageToken")
        if not page_token:
            break

    if report_stage is not None:
        report_stage("Membuat folder jika belum tersedia")
    folder = service.files().create(
        body={
            "name": DRIVE_FOLDER_NAME,
            "mimeType": "application/vnd.google-apps.folder",
            "parents": ["root"],
        },
        fields="id",
    ).execute()
    return folder["id"]


def upload_photo(file_path):
    """Unggah satu foto JPEG dan kembalikan ID berkas, atau None jika gagal."""
    service = None
    media = None
    stage = "Menyiapkan file foto"

    def report_stage(name):
        nonlocal stage
        stage = name
        print(f"Tahap: {stage}")

    try:
        report_stage("Menyiapkan file foto")
        photo_path = Path(file_path)
        if not photo_path.is_file():
            raise FileNotFoundError("File foto tidak tersedia.")

        report_stage("Autentikasi Google Drive")
        credentials = authenticate_drive()
        if credentials is None:
            print("Upload dibatalkan karena autentikasi gagal.")
            return None

        report_stage("Membuat service")
        service = build("drive", "v3", credentials=credentials)
        folder_id = get_or_create_folder(service, report_stage)

        report_stage("Menyiapkan file foto")
        media = MediaFileUpload(str(photo_path), mimetype="image/jpeg")
        report_stage("Mengunggah foto")
        result = service.files().create(
            body={"name": photo_path.name, "parents": [folder_id]},
            media_body=media,
            fields="id,name",
        ).execute()
        file_id = result["id"]
        print("Upload Google Drive berhasil.")
        return file_id

    except Exception as error:
        report_error(error, stage)
        print("Foto lokal tetap disimpan.")
        return None
    finally:
        # Masing-masing cleanup ditangani terpisah agar error utama tidak tertutup.
        print("Tahap: Membersihkan resource")
        if media is not None:
            try:
                media.stream().close()
            except Exception as error:
                report_error(error, "Membersihkan resource (file foto)", cleanup=True)
        if service is not None:
            try:
                service.close()
            except Exception as error:
                report_error(error, "Membersihkan resource (service)", cleanup=True)


def main():
    parser = argparse.ArgumentParser(description="Unggah satu foto JPEG ke Google Drive.")
    parser.add_argument("file_path", help="Path file foto JPEG yang akan diunggah")
    args = parser.parse_args()
    return 0 if upload_photo(args.file_path) is not None else 1


if __name__ == "__main__":
    raise SystemExit(main())
