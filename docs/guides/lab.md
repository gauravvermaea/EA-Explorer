# The Lab

EA Explorer to try in your browser, with nothing to install: your own copy in a GitHub Codespace, with the sample data and no sign-in (Release 19, D1171).

On screen: System Admin > Tools > Setup > Setup guides > The Lab (the deploy page, the same as the deploy repository's: https://gauravvermaea.github.io/EA-Explorer-Deploy/), where you fill in your values and get every command ready to copy. On the machine: `eax setup lab`. In Jenkins: the `setup` pipeline with `lab`.

## Steps

### 1. Launch it

On the website or the deploy page, Launch the Lab (top right): it says what the Lab needs, then I understand: open the Lab on GitHub. It needs a GitHub account (a free one is enough) and uses that account's free monthly Codespaces allowance; nothing is charged unless you have added a payment method on GitHub.

### 2. Create the codespace

GitHub asks you to sign in and to confirm creating the codespace (4 cores, 16 GB). It is yours alone: do not put real data in it.

### 3. Wait for the first start

Several minutes the first time: the terminal shows EA Explorer being fetched, started and the Protea Insurance sample loaded, then the address of the screens. Later starts take a minute or two.

### 4. Open the screens

The Ports tab, port 8000 (EA Explorer), opens it in a new tab with no sign-in: you are its one Super Admin. Reports are port 8001 and Documents 8002. Backups, updates, certificate and password rotation, the self-test, Jenkins and SonarQube are shown greyed: Not available in the Lab.

### 5. Learn with it

The tutorials say whether each works in the Lab (most do); the videos show the same screens.

### 6. Delete it when you are done

github.com/codespaces > the codespace > Delete: a stopped codespace keeps using your free storage.
