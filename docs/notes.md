# Technical Notes

## Biggest Docker problem and how I solved it

I ran into two main issues while setting up the project.

First, Docker Desktop refused to start on my Windows laptop due to a WSL error
(RegisterDistro ... E_INVALIDARG). I spent two days trying to fix it—updating WSL,
checking BIOS virtualization, and enabling Virtual Machine Platform—but nothing worked.
To move forward, I switched to GitHub Codespaces and ran the exact same Dockerfile and
compose setup there.

Once the container was running, it kept crashing with a 502 error. Checking docker ps
and the logs (docker compose logs) showed
sqlite3.OperationalError: unable to open database file. It turned out app.py had the
database path hard-coded to /app/shamaa.db, where the non-root container user didn't
have write permissions, and it was ignoring the SHAMAA_DB environment variable. I
updated app.py to read from SHAMAA_DB pointing to /data/shamaa.db inside a mounted
volume, rebuilt the image, and the container finally stayed healthy.

## Most important Git/GitHub lesson

My biggest takeaway was realizing that my Codespaces environment builds from what's
actually pushed to GitHub, not my local edits—so fixing app.py locally didn't change
anything until I committed, pushed, and pulled the updates. I also got into the habit of
writing clear commit messages instead of "Add files via upload", double-checking with
git ls-files that .env and .db files weren't tracked, and working on a separate
branch with Pull Requests instead of pushing straight to main.

next time I will read the logs first before changing settings.
