#!/usr/bin/env python3
"""Upload outputs/web/ to kalinflash.com/spaceflight/ by encrypted FTP (Kalin, 2026-12-22).

GitHub runs this after every build (.github/workflows/upload.yml). It only sends what
changed: the server keeps a list of what was uploaded (upload-manifest.json, a hash per
file), and this compares the build with it. Standard library only, so the login is never
handed to anyone else's code.

The login comes from the environment, from the repo's Actions secrets:
  FTP_SERVER, FTP_USERNAME, FTP_PASSWORD
The FTP account opens straight into the spaceflight folder and can't see the rest of the
site. If the three aren't set, nothing happens and the run still passes.

What it won't do:
  - send the password unencrypted, or to a server it can't identify
  - upload into a folder that holds WordPress, or that doesn't already hold this site
  - delete anything it didn't upload itself

Usage: python3 scripts/upload_site.py [--dry-run] [--everything]
  --dry-run     connect, check the folder and count the changes, but change nothing
  --everything  send every file again (after changing files on the server by hand)
"""
import argparse
import ftplib
import hashlib
import html
import io
import json
import os
import queue
import re
import ssl
import sys
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "outputs" / "web"
MANIFEST = "upload-manifest.json"
CONNECTIONS = 4
TRIES = 4
TIMEOUT = 60
SAVE_EVERY = 200        # files between saves of the manifest, so a cut-off run can resume

# Shared hosting answers with the server's own certificate, not the domain's. GoDaddy's
# servers are all under this name, so a valid certificate for it is accepted too.
HOST_SUFFIXES = (".secureserver.net",)

WORDPRESS = {"wp-config.php", "wp-content", "wp-admin", "wp-includes"}
SITE_SIGNS = {"index.html", "img", "assets"}


class Stop(Exception):
    """A problem Kalin (or Claude) has to fix. The message says how."""


def say(text):
    print(text, flush=True)


def summary(text):
    say(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text + "\n\n")


# --- The connection -----------------------------------------------------------------

def name_matches(pattern, host):
    pattern, host = pattern.lower(), host.lower()
    if pattern.startswith("*."):
        return host.partition(".")[2] == pattern[2:]
    return pattern == host


class Ftp(ftplib.FTP_TLS):
    """FTP_TLS that resumes the control connection's TLS session for each transfer, which
    many servers insist on, and that checks whose certificate it was shown."""

    def ntransfercmd(self, cmd, rest=None):
        conn, size = ftplib.FTP.ntransfercmd(self, cmd, rest)
        if self._prot_p:
            conn = self.context.wrap_socket(conn, server_hostname=self.host,
                                            session=self.sock.session)
        return conn, size

    def check_certificate(self):
        names = [v for k, v in self.sock.getpeercert().get("subjectAltName", ()) if k in ("DNS", "IP Address")]
        if any(name_matches(n, self.host) for n in names):
            return
        if any(n.lower().endswith(HOST_SUFFIXES) for n in names):
            return
        raise Stop("The server's certificate is valid, but for another name: " + ", ".join(names[:6])
                   + ". If one of those is your GoDaddy server, put it in the FTP_SERVER secret.")

    def put(self, name, data):
        self.voidcmd("TYPE I")
        conn = self.transfercmd("STOR " + name)
        try:
            conn.sendall(data)
            if isinstance(conn, ssl.SSLSocket):
                try:
                    conn.unwrap()
                except OSError:     # some servers hang up first; the reply below decides
                    pass
        finally:
            conn.close()
        self.voidresp()

    def get(self, name):
        out = io.BytesIO()
        self.retrbinary("RETR " + name, out.write)
        return out.getvalue()


def connect():
    context = ssl.create_default_context()
    context.check_hostname = False      # Ftp.check_certificate does it, with GoDaddy's names
    ftp = Ftp(context=context, timeout=TIMEOUT)
    host = os.environ["FTP_SERVER"].strip().removeprefix("ftp://").strip("/")
    try:
        ftp.connect(host, 21)
    except OSError as e:
        raise ConnectionError(f"Can't reach the FTP server ({type(e).__name__}). Check the FTP_SERVER "
                              "secret; if it's right, GoDaddy may be turning GitHub's computers away.") from e
    try:
        ftp.auth()
    except ftplib.error_perm as e:
        raise Stop(f"The server won't encrypt the connection ({e}), so the password wasn't sent.") from e
    except ssl.SSLCertVerificationError as e:
        raise Stop(f"The server's certificate can't be trusted ({e.verify_message}), so the password "
                   "wasn't sent.") from e
    ftp.check_certificate()
    try:
        ftp.login(os.environ["FTP_USERNAME"].strip(), os.environ["FTP_PASSWORD"], secure=False)
    except ftplib.error_perm as e:
        # Never retried: hosts lock an account out after a few wrong passwords.
        raise Stop("The server refused the login. Check the FTP_USERNAME secret (the whole name, "
                   "with @kalinflash.com) and the FTP_PASSWORD secret.") from e
    ftp.prot_p()
    return ftp


def with_retries(what, job):
    for n in range(1, TRIES + 1):
        try:
            return job()
        except (OSError, EOFError, ftplib.error_temp, ftplib.error_reply, ftplib.error_proto) as e:
            if n == TRIES:
                raise
            say(f"  {what}: {type(e).__name__}; trying again ({n} of {TRIES - 1})")
            time.sleep(3 * n)


# --- What to send -------------------------------------------------------------------

def local_files():
    files = {}
    for p in sorted(WEB.rglob("*")):
        if p.is_file():
            files[p.relative_to(WEB).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    if "index.html" not in files or len(files) < 1000:
        raise Stop(f"outputs/web/ holds only {len(files)} files, so the build looks incomplete. "
                   "Nothing was uploaded.")
    return files


def look_around(ftp):
    """Make sure this is the right folder, and return what was uploaded last time."""
    try:
        names = {n.rstrip("/").rsplit("/", 1)[-1] for n in ftp.nlst()}
    except ftplib.error_perm:       # some servers say 550 for an empty folder
        names = set()
    if names & WORDPRESS:
        raise Stop("This FTP account opens in the WordPress folder, not in spaceflight, so nothing was "
                   "uploaded. Make a new FTP account whose Directory is public_html/spaceflight.")
    if MANIFEST in names:
        try:
            return json.loads(ftp.get(MANIFEST))["files"]
        except (ValueError, KeyError, TypeError):
            say("The list of uploaded files on the server can't be read, so every file goes up again.")
            return {}
    if not SITE_SIGNS <= names:
        raise Stop("This FTP account opens in a folder that doesn't hold the spaceflight site, so nothing "
                   "was uploaded. Its Directory should be public_html/spaceflight, the folder you filled "
                   "with FileZilla.")
    say("First automatic upload: there's no list on the server yet, so every file goes up.")
    return {}


# --- Sending it ---------------------------------------------------------------------

class Uploader:
    def __init__(self, ftp, done):
        self.ftp = ftp                  # for folders, the manifest and deletions
        self.done = done                # what the server is known to hold: name -> hash
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.errors = []
        self.count = 0

    def again(self, what, job):
        """Run job(ftp) on the main connection, reconnecting if it dropped."""
        def attempt():
            if self.ftp is None:
                self.ftp = connect()
            try:
                return job(self.ftp)
            except ftplib.error_perm:
                raise
            except Exception:
                self.ftp.close()
                self.ftp = None
                raise
        return with_retries(what, attempt)

    def save(self):
        with self.lock:
            data = json.dumps({"files": dict(sorted(self.done.items()))}, indent=0).encode()
        self.again("saving the list", lambda ftp: ftp.put(MANIFEST, data))

    def make_folders(self, names):
        folders = set()
        for name in names:
            parts = name.split("/")[:-1]
            folders.update("/".join(parts[:i]) for i in range(1, len(parts) + 1))
        have = {"/".join(n.split("/")[:i]) for n in self.done for i in range(1, n.count("/") + 1)}

        def make(folder):
            def job(ftp):
                try:
                    ftp.mkd(folder)
                except ftplib.error_perm:   # already there; if not, the upload will say so
                    pass
            return job
        for folder in sorted(folders - have):
            self.again(folder, make(folder))

    def send(self, names, hashes):
        todo = queue.Queue()
        for name in names:
            todo.put(name)
        total = len(names)
        base = self.count

        def worker():
            ftp = None
            try:
                while not self.stop.is_set():
                    try:
                        name = todo.get_nowait()
                    except queue.Empty:
                        return
                    data = (WEB / name).read_bytes()

                    def job():
                        nonlocal ftp
                        try:
                            if ftp is None:
                                ftp = connect()
                            ftp.put(name, data)
                        except Exception:
                            if ftp is not None:
                                ftp.close()
                            ftp = None
                            raise
                    with_retries(name, job)
                    with self.lock:
                        self.done[name] = hashes[name]
                        self.count += 1
            except Exception as e:
                with self.lock:
                    self.errors.append(e if isinstance(e, Stop) else Stop(f"{type(e).__name__}: {e}"))
                self.stop.set()
            finally:
                if ftp is not None:
                    try:
                        ftp.quit()
                    except Exception:
                        ftp.close()

        threads = [threading.Thread(target=worker, daemon=True) for _ in range(min(CONNECTIONS, total))]
        for t in threads:
            t.start()
        saved = self.count
        while any(t.is_alive() for t in threads):
            time.sleep(0.2)
            if self.count - saved >= SAVE_EVERY:
                saved = self.count
                say(f"  {self.count - base} of {total}")
                self.save()
        if self.errors:
            raise self.errors[0]

    def remove(self, names):
        def delete(name):
            def job(ftp):
                try:
                    ftp.delete(name)
                except ftplib.error_perm:   # already gone
                    pass
            return job
        for name in names:
            self.again(name, delete(name))
            del self.done[name]
        # Folders this left empty. rmd refuses if anything is still inside.
        folders = {"/".join(n.split("/")[:i]) for n in names for i in range(1, n.count("/") + 1)}
        for folder in sorted(folders, key=lambda f: -f.count("/")):
            if not any(n.startswith(folder + "/") for n in self.done):
                def rmd(ftp, folder=folder):
                    try:
                        ftp.rmd(folder)
                    except ftplib.error_perm:
                        pass
                self.again(folder, rmd)


# GoDaddy's servers run Imunify360, which answers visitors from some internet addresses with a
# small "being verified" page (status 200, needs JavaScript) before the site is asked at all. It
# goes by address, so GitHub's machines get it now and then, and so can Discord's
# (docs/notes/link-previews-2026-12-27.md).
ROBOT_CHECK = b"request is being verified"


def check_live(url):
    """Is the home page on the web the one just uploaded? A warning, never a failure."""
    want = (WEB / "index.html").read_bytes()
    try:
        req = urllib.request.Request(f"{url}?uploaded={int(time.time())}",
                                     headers={"User-Agent": "Mozilla/5.0 (upload check)"})
        with urllib.request.urlopen(req, timeout=30) as r:
            got = r.read()
    except Exception as e:
        say(f"::warning::Uploaded, but couldn't open {url} to check it ({e}).")
        return
    if got == want:
        summary(f"Checked: {url} shows the new build.")
        check_previews(url)
    elif ROBOT_CHECK in got:
        summary(f"Uploaded, but {url} couldn't be checked: GoDaddy's robot check answered instead of the "
                "site. People's browsers pass it by themselves; link previews (Discord) can't.")
    else:
        say(f"::warning::Uploaded, but {url} isn't showing exactly this build. It may be a cache at "
            "GoDaddy catching up; look at the page, and if it's still old, check the FTP account's folder.")


# How the bots that make link previews name themselves.
PREVIEW_BOTS = {
    "Discord": "Mozilla/5.0 (compatible; Discordbot/2.0; +https://discordapp.com)",
    "Facebook": "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)",
    "X": "Twitterbot/1.0",
    "Slack": "Slackbot-LinkExpanding 1.0 (+https://api.slack.com/robots)",
}


def check_previews(url):
    """Would a link to the site get its preview card? (Kalin, 2026-12-27: Discord showed none.)
    Asks for the home page and its og:image under each bot's name, since a host can turn bots
    away while people get in. It can't catch a block on a bot's own addresses, which is what
    GoDaddy's robot check does. A warning, never a failure."""
    def get(address, agent):
        req = urllib.request.Request(address, headers={"User-Agent": agent})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.headers.get_content_type(), r.read()

    fine = []
    for name, agent in PREVIEW_BOTS.items():
        try:
            _, page = get(url, agent)
            found = re.search(rb'<meta property="og:image" content="([^"]+)"', page)
            if not found:
                say(f"::warning::{name}'s preview bot gets a page without the preview tags "
                    f"({len(page)} bytes, starting {page[:120]!r}).")
                continue
            kind, picture = get(html.unescape(found[1].decode()), agent)
            if not kind.startswith("image/"):
                say(f"::warning::{name}'s preview bot gets {kind} instead of the preview picture.")
                continue
            fine.append(name)
        except Exception as e:
            say(f"::warning::{name}'s preview bot can't get in ({e}).")
    if fine:
        summary(f"Link previews: the page and its picture open for {', '.join(fine)}.")


def run(args):
    if not all(os.environ.get(k, "").strip() for k in ("FTP_SERVER", "FTP_USERNAME", "FTP_PASSWORD")):
        summary("Not set up yet: the FTP_SERVER, FTP_USERNAME and FTP_PASSWORD secrets aren't all there, "
                "so nothing was uploaded.")
        return
    hashes = local_files()
    ftp = with_retries("connecting", connect)
    say("Connected, encrypted, and logged in.")
    try:
        done = look_around(ftp)
    except ftplib.all_errors as e:
        raise Stop(f"Logged in, but the server wouldn't open an encrypted transfer ({type(e).__name__}: {e}). "
                   "GoDaddy's cPanel plans sometimes do this; the way around it is SFTP. Ask Claude.") from e

    gone = sorted(n for n in done if n not in hashes)
    changed = [n for n in hashes if args.everything or done.get(n) != hashes[n]]
    size = sum((WEB / n).stat().st_size for n in changed) / 1e6
    if args.dry_run:
        summary(f"Dry run: would upload {len(changed)} files ({size:.1f} MB) and delete {len(gone)}. "
                "Nothing was changed.")
        return
    if not changed and not gone:
        summary("Nothing to upload: the site already matches the build.")
        return
    say(f"Uploading {len(changed)} files ({size:.1f} MB); deleting {len(gone)}.")

    up = Uploader(ftp, dict(done))
    for name in changed:                # not known to be good again until each is sent
        up.done.pop(name, None)
    # Pictures, scripts and data first, then the pages that use them, then the server's own rules
    # (.htaccess), which name pages that have to be there already (scripts/addresses.py).
    rules = [n for n in changed if n.rsplit("/", 1)[-1] == ".htaccess"]
    pages = [n for n in changed if n.endswith(".html")]
    rest = [n for n in changed if n not in pages and n not in rules]
    up.save()
    try:
        up.make_folders(changed)
        up.send(rest, hashes)
        up.send(pages, hashes)
        up.send(rules, hashes)
        up.remove(gone)
    finally:
        up.save()
    summary(f"Uploaded {len(changed)} files ({size:.1f} MB) and deleted {len(gone)}.")
    if os.environ.get("SITE_URL"):
        check_live(os.environ["SITE_URL"])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--everything", action="store_true")
    try:
        run(ap.parse_args())
    except (Stop, *ftplib.all_errors) as e:
        summary(f"::error::{e}" if os.environ.get("GITHUB_ACTIONS") else f"Stopped: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
