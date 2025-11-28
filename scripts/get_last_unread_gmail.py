#!/usr/bin/env python3
"""
Get the last unread Gmail message using IMAP.

Usage:
  - Set environment variables GMAIL_USER and GMAIL_PASSWORD (app password) before running.
  - python scripts/get_last_unread_gmail.py

This script connects to imap.gmail.com via SSL and searches for UNSEEN messages in INBOX.
It prints the most recent unread message (headers + best-effort plain-text body).

Security: Prefer using an App Password for Gmail (if your account has 2FA). Do NOT commit credentials.
"""
import os
import imaplib
import email
from email.header import decode_header
import sys

IMAP_HOST = "imap.gmail.com"
IMAP_PORT = 993


def decode_mime_words(s):
    try:
        parts = decode_header(s)
    except Exception:
        return s
    decoded = ""
    for part, enc in parts:
        if isinstance(part, bytes):
            try:
                decoded += part.decode(enc or "utf-8", errors="replace")
            except Exception:
                decoded += part.decode("utf-8", errors="replace")
        else:
            decoded += part
    return decoded


def get_first_text_part(msg):
    # Walk the message and return the first text/plain part. If none, return first text/html as fallback.
    text_html = None
    for part in msg.walk():
        ctype = part.get_content_type()
        disp = str(part.get("Content-Disposition"))
        if ctype == "text/plain" and "attachment" not in disp:
            try:
                return part.get_payload(decode=True).decode(part.get_content_charset() or "utf-8", errors="replace")
            except Exception:
                return part.get_payload(decode=True).decode("utf-8", errors="replace")
        if ctype == "text/html" and "attachment" not in disp and text_html is None:
            try:
                text_html = part.get_payload(decode=True).decode(part.get_content_charset() or "utf-8", errors="replace")
            except Exception:
                text_html = part.get_payload(decode=True).decode("utf-8", errors="replace")
    return text_html or ""


def main():
    user = os.environ.get("GMAIL_USER")
    password = os.environ.get("GMAIL_PASSWORD")

    if not user or not password:
        print("Missing credentials. Set GMAIL_USER and GMAIL_PASSWORD environment variables.")
        sys.exit(2)

    try:
        imap = imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT)
        imap.login(user, password)
    except imaplib.IMAP4.error as e:
        print(f"IMAP login failed: {e}")
        sys.exit(3)
    except Exception as e:
        print(f"Failed to connect to IMAP server: {e}")
        sys.exit(4)

    try:
        imap.select("INBOX")
        typ, data = imap.search(None, 'UNSEEN')
        if typ != 'OK':
            print("Failed to search mailbox.")
            sys.exit(5)
        ids = data[0].split()
        if not ids:
            print("No unread messages found.")
            imap.logout()
            return
        # Use the most recent unread message (last in ids)
        last_id = ids[-1]
        typ, msg_data = imap.fetch(last_id, '(RFC822)')
        if typ != 'OK':
            print("Failed to fetch message.")
            sys.exit(6)
        raw = msg_data[0][1]
        msg = email.message_from_bytes(raw)

        subject = decode_mime_words(msg.get('Subject', ''))
        from_ = decode_mime_words(msg.get('From', ''))
        date = msg.get('Date', '')

        print("--- Last unread message ---")
        print(f"From: {from_}")
        print(f"Date: {date}")
        print(f"Subject: {subject}")
        print()

        body = get_first_text_part(msg)
        if body:
            print("Body (first text/plain or text/html):\n")
            print(body)
        else:
            print("(No body text available)")

        # Optionally mark the message as Seen? We do not change flags by default.

        imap.logout()
    except Exception as e:
        print(f"Error while reading messages: {e}")
        try:
            imap.logout()
        except Exception:
            pass
        sys.exit(7)


if __name__ == '__main__':
    main()
