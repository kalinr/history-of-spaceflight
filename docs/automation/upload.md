# Uploading to kalinflash.com

*(Kalin, 2026-12-22: "did you say we can set github to automatically push the build to kalinflash.com/spaceflight? can we set that up?")*

After every successful build, `.github/workflows/upload.yml` ("Upload to kalinflash.com") sends what changed in `outputs/web/` to www.kalinflash.com/spaceflight/ over encrypted FTP. The work is in `scripts/upload_site.py`, which uses only Python's standard library, so the login never passes through someone else's action.

So **a push to `main` goes live**, a few minutes later, including pushes by the automatic checks.

## Setup (once, by Kalin; Claude never sees the login)
1. **A login that only opens this folder.** GoDaddy: Web Hosting → Manage → FTP Manager (cPanel's "FTP Accounts"). Log in: `github`. Directory: `public_html/spaceflight`, replacing whatever cPanel fills in. Quota: Unlimited.
2. **Three secrets** at https://github.com/kalinr/history-of-spaceflight/settings/secrets/actions: `FTP_SERVER` (the host FileZilla uses), `FTP_USERNAME` (the whole name, `github@kalinflash.com`), `FTP_PASSWORD`. They're encrypted and hidden in the logs, and forks and pull requests can't read them.
3. **Test:** Actions tab → "Upload to kalinflash.com" → Run workflow, with "Test only" ticked. Then run it again without.

Until the secrets are there, the workflow passes and does nothing.

## How it behaves
- The server keeps `upload-manifest.json`, a hash for each file uploaded. Only differences are sent; a run that was cut off picks up where it stopped. The first run has no list, so it sends everything (about 2,750 files, 360 MB).
- Pictures and scripts go first, then pages, then the server's rules (`.htaccess`), then deletions.
- It deletes only files it uploaded itself. Leftovers from the FileZilla upload of 2026-12-18 stay until Kalin removes them (`farthest/`, if it's there, is a dropped page).
- It stops, changing nothing, if the folder holds WordPress, doesn't already hold this site, if the build looks incomplete, or if the connection isn't encrypted to a server with a valid certificate (for the FTP host or a GoDaddy server, `*.secureserver.net`).
- Afterwards it opens the home page and warns if it isn't the new build.
- **After changing files on the server by hand**, run it with "Send every file again", since the list won't know.

## If a run fails
Read the message on the run's page (`gh run view <id> --log`); each one says what to fix. The one that needs a code change: "the server wouldn't open an encrypted transfer". GoDaddy's help says its cPanel plans can refuse those. Don't fall back to plain FTP, which sends the password in the open. Use SFTP instead, which on GoDaddy works only for the main cPanel user, so ask Kalin first: that login reaches the whole hosting account.

**If the whole section shows a server error**, the likely cause is `.htaccess` in the spaceflight folder (our "page not found" page and the old addresses; `scripts/addresses.py`). Delete it in cPanel's File Manager (Settings → Show Hidden Files) and everything else works again. Then fix it in the repo.

**To pause it:** Actions tab → "Upload to kalinflash.com" → the "…" menu → Disable workflow.
