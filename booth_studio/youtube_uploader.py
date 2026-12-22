#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube Data API v3 完全自動 Shorts アップローダー
- config/youtube_client_secret.json と config/youtube_token.json を使用
- 初回のみ OAuth ブラウザ認証（--auth-only またはアップロード時に自動実行）し、以後は refresh_token で自動更新
"""

import argparse
import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SECRET = ROOT_DIR / "config" / "youtube_client_secret.json"
DEFAULT_TOKEN = ROOT_DIR / "config" / "youtube_token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def get_credentials(secret_path: Path, token_path: Path) -> Credentials:
    creds = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not secret_path.exists():
                raise FileNotFoundError(
                    f"OAuthクライアント設定ファイルが見つかりません: {secret_path}\n"
                    "Google Cloud Console で「デスクトップアプリ」OAuthクライアントJSONを取得し、"
                    f"{secret_path} として保存してください。"
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(secret_path), SCOPES)
            creds = flow.run_local_server(port=0)
        token_path.parent.mkdir(parents=True, exist_ok=True)
        token_path.write_text(creds.to_json(), encoding="utf-8")
    return creds


def upload_video(
    video_path: Path,
    title: str,
    description: str,
    tags: list,
    privacy: str,
    secret_path: Path,
    token_path: Path,
    publish_at: str = "",
) -> dict:
    if not video_path.exists():
        raise FileNotFoundError(f"動画ファイルが見つかりません: {video_path}")

    creds = get_credentials(secret_path, token_path)
    youtube = build("youtube", "v3", credentials=creds)

    status_body = {
        "privacyStatus": "private" if publish_at else privacy,
        "selfDeclaredMadeForKids": False,
    }
    if publish_at:
        status_body["publishAt"] = publish_at

    body = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": tags,
            "categoryId": "20",  # Gaming (配信ツール/VTuber向け)
        },
        "status": status_body,
    }

    media = MediaFileUpload(str(video_path), mimetype="video/mp4", chunksize=1024 * 1024, resumable=True)
    req = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = req.next_chunk()
        if status:
            print(f"Uploading... {int(status.progress() * 100)}%", flush=True)

    video_id = response["id"]
    result = {
        "video_id": video_id,
        "shorts_url": f"https://youtube.com/shorts/{video_id}",
        "watch_url": f"https://www.youtube.com/watch?v={video_id}",
        "privacyStatus": response.get("status", {}).get("privacyStatus", status_body["privacyStatus"]),
    }
    if publish_at:
        result["publishAt"] = response.get("status", {}).get("publishAt", publish_at)
    return result


def main():
    parser = argparse.ArgumentParser(description="YouTube Shorts 完全自動アップローダー (YouTube Data API v3)")
    parser.add_argument("--video", type=Path, help="アップロードするMP4ファイルパス")
    parser.add_argument("--title", default="", help="動画タイトル (100文字以内)")
    parser.add_argument("--description", default="", help="動画説明欄")
    parser.add_argument("--description-file", type=Path, help="説明欄テキストファイルパス")
    parser.add_argument("--tags", default="OBS素材,VTuber素材,配信素材,Shorts", help="カンマ区切りタグ")
    parser.add_argument("--privacy", choices=["public", "unlisted", "private"], default="public", help="公開設定")
    parser.add_argument("--publish-at", default="", help="予約公開日時 (ISO 8601 UTC 例: 2026-12-23T10:00:00Z)")
    parser.add_argument("--secret", type=Path, default=DEFAULT_SECRET, help="client_secret JSONパス")
    parser.add_argument("--token", type=Path, default=DEFAULT_TOKEN, help="保存先token JSONパス")
    parser.add_argument("--auth-only", action="store_true", help="OAuthトークン取得・更新のみ実行")
    args = parser.parse_args()

    if args.auth_only:
        creds = get_credentials(args.secret, args.token)
        print("OK: OAuth token verified/saved ->", args.token, "valid:", creds.valid)
        return

    if not args.video or not args.title:
        parser.error("--auth-only 以外では --video と --title が必須です")

    desc = args.description
    if args.description_file and args.description_file.exists():
        desc = args.description_file.read_text(encoding="utf-8")

    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    res = upload_video(
        video_path=args.video,
        title=args.title,
        description=desc,
        tags=tags,
        privacy=args.privacy,
        secret_path=args.secret,
        token_path=args.token,
        publish_at=args.publish_at,
    )
    print("PUBLISHED:", res)


if __name__ == "__main__":
    main()
