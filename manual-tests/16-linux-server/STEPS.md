# 16 Linux server step by step

A new Linux server made ready and EA Explorer installed on it from the deploy repository, as a site does it: the disk, Docker, the install, its name and certificate, a check from a laptop, a reboot, a nightly backup. Needs a new Ubuntu 24.04 LTS server or VM (16 GB of memory, 4 cores, a 100 GB disk or more) with a user that may use sudo, a DNS name for it, and its certificate and key (PEM files). No test data.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 16-01

**Do:** Set up: sign in to the server over SSH as your user. df -h / and sudo vgs (Ubuntu's installer often gives the main partition only 100 GB of a bigger disk). If vgs shows space under VFree: sudo lvextend -r -l +100%FREE /dev/mapper/ubuntu--vg-ubuntu--lv, then df -h / again.

**Should happen:** / has at least 30 GB free (an install needs about 30 GB); after lvextend, df -h / shows the whole disk.

## 16-02

**Do:** Docker: curl -fsSL https://get.docker.com | sudo sh, then sudo usermod -aG docker $USER; sign out and in again; docker run --rm hello-world; docker compose version.

**Should happen:** hello-world prints its greeting without sudo; docker compose version answers (v2).

## 16-03

**Do:** git clone https://github.com/gauravvermaea/EA-Explorer-Deploy.git ~/ea-explorer && cd ~/ea-explorer, then ./install.sh server

**Should happen:** Each step said as it goes: the machine checked (Docker running, Compose, disk, memory, the ports), the settings made with strong random passwords, the release's images pulled, EA Explorer started and waited for, then the admin logins once, on the screen only. Save them in your password manager.

## 16-04

**Do:** Its name: ./eax hostname set <your DNS name>, then ./eax restart. ./eax url

**Should happen:** The url printed is https://<your DNS name>; the DNS record points at the server (nslookup <your DNS name> from a laptop).

## 16-05

**Do:** Its certificate: copy the certificate and key files into ~/ea-explorer/work/certs-in (eax runs in its own container, which sees this folder only), then ./eax certs front install --cert work/certs-in/<cert file> --key work/certs-in/<key file>, and ./eax certs front

**Should happen:** The certificate is checked (it covers the name, the key matches) and used at once, no restart; certs front shows its names, issuer and end date.

## 16-06

**Do:** From a laptop on the network open https://<your DNS name> and sign in as the Super Admin.

**Should happen:** The browser trusts the page (no warning); the home page opens; the top left shows the release you installed.

## 16-07

**Do:** On the server: ./eax status, then ./eax images pull --missing --with-tests and ./eax test smoke

**Should happen:** Every container running, no problem listed; the smoke test passes (every role signs in, every area answers).

## 16-08

**Do:** sudo reboot; when the server is back, sign in over SSH: cd ~/ea-explorer && ./eax status. If it is not running: ./eax up --wait-all

**Should happen:** EA Explorer is running again by itself, or up starts it; either way every model, setting and password is as before (sign in from the laptop again). Note which one it was.

## 16-09

**Do:** A nightly backup: ./eax schedule add "Nightly backup (16)" --at 01:30 -- backup nightly, then ./eax schedule list. The next morning: ./eax backups nightly

**Should happen:** The schedule is listed (also on System Admin › Tools › Command centre); the next morning a backup tagged nightly is listed, status ok.

## 16-10

**Do:** Follow tutorial S-01 (Install the full EA Explorer) on this server from its first step, as a new reader would; note every step whose words do not match what happens.

**Should happen:** Every step of S-01 can be done as written; each mismatch is noted with the step's number.

## 16-11

**Do:** Clean up: ./eax schedule remove <the schedule's id>; then ./eax cleanup --all --yes in ~/ea-explorer (this deletes this test installation's data) and rm -rf ~/ea-explorer; take the DNS record away. Keep Docker if the server is kept.

**Should happen:** docker ps -a shows no EA Explorer container; ~/ea-explorer is gone; nothing of the test is left but Docker.
