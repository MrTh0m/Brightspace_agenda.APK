"""Envoi d'un AAB sur une piste de test du Play Store (API Google Play
Developer, v3), avec le compte de service du secret PLAY_SERVICE_ACCOUNT_JSON.

Usage : play_upload.py <package> <fichier.aab> <piste> <statut> [notes.txt]
  piste   alpha (test fermé par défaut), beta, internal, ou le nom d'une
          piste de test fermé personnalisée ; jamais production
  statut  completed (diffusée aux testeurs) ou draft (à valider dans la console)
"""
import base64
import json
import os
import sys

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPE = "https://www.googleapis.com/auth/androidpublisher"


def service_account_info(raw: str):
    """Le contenu du fichier .json du compte de service, tel quel ou encodé
    en base64. Rien du secret n'est affiché en cas d'erreur."""
    text = raw.strip().lstrip("\ufeff")
    if not text.startswith("{"):
        try:
            text = base64.b64decode(text, validate=True).decode("utf-8").strip()
        except (ValueError, UnicodeDecodeError):
            pass
    try:
        info = json.loads(text)
    except ValueError:
        info = None
    if not isinstance(info, dict) or info.get("type") != "service_account" or "private_key" not in info:
        print("::error::Le secret PLAY_SERVICE_ACCOUNT_JSON doit contenir tout le fichier .json de la clé du "
              "compte de service (Google Cloud > IAM > Comptes de service > Clés > Ajouter une clé > JSON), "
              f"qui commence par {{ et contient \"type\": \"service_account\". Reçu : {len(raw)} caractères.")
        return None
    return info


def main() -> int:
    package, aab, track, status = sys.argv[1:5]
    notes_file = sys.argv[5] if len(sys.argv) > 5 else ""
    if track == "production":
        print("::error::L'envoi automatique en production est refusé : publiez-la depuis la Play Console.")
        return 1
    if status not in ("completed", "draft"):
        print(f"::error::Statut inconnu : {status} (completed ou draft)")
        return 1
    info = service_account_info(os.environ.get("PLAY_SERVICE_ACCOUNT_JSON", ""))
    if info is None:
        return 1
    creds = service_account.Credentials.from_service_account_info(info, scopes=[SCOPE])
    edits = build("androidpublisher", "v3", credentials=creds, cache_discovery=False).edits()

    edit = edits.insert(packageName=package, body={}).execute()["id"]
    bundle = edits.bundles().upload(
        packageName=package, editId=edit,
        media_body=MediaFileUpload(aab, mimetype="application/octet-stream", resumable=True),
    ).execute()
    code = str(bundle["versionCode"])
    release = {"versionCodes": [code], "status": status}
    if notes_file and os.path.isfile(notes_file):
        text = open(notes_file, encoding="utf-8").read().strip()[:500]
        if text:
            release["releaseNotes"] = [{"language": "fr-FR", "text": text}]
    edits.tracks().update(
        packageName=package, editId=edit, track=track,
        body={"track": track, "releases": [release]},
    ).execute()
    edits.commit(packageName=package, editId=edit).execute()
    print(f"::notice::versionCode {code} envoyé sur la piste {track} ({status}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
