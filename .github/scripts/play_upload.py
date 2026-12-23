"""Envoi d'un AAB sur une piste de test du Play Store (API Google Play
Developer, v3), avec le compte de service du secret PLAY_SERVICE_ACCOUNT_JSON.

Usage : play_upload.py <package> <fichier.aab> <piste> <statut> [notes.txt]
  piste   alpha (test fermé par défaut), beta, internal, ou le nom d'une
          piste de test fermé personnalisée ; jamais production
  statut  completed (diffusée aux testeurs) ou draft (à valider dans la console)
"""
import json
import os
import sys

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPE = "https://www.googleapis.com/auth/androidpublisher"


def main() -> int:
    package, aab, track, status = sys.argv[1:5]
    notes_file = sys.argv[5] if len(sys.argv) > 5 else ""
    if track == "production":
        print("::error::L'envoi automatique en production est refusé : publiez-la depuis la Play Console.")
        return 1
    if status not in ("completed", "draft"):
        print(f"::error::Statut inconnu : {status} (completed ou draft)")
        return 1
    info = json.loads(os.environ["PLAY_SERVICE_ACCOUNT_JSON"])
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
