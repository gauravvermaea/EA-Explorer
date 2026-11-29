# 00 Setup

Before any area: sign in and connect your AI client. Each area then loads its own data and removes it at its end; this area makes nothing.

Made by tools/manual_tests.py from cases.py. Record the results in manual-tests.xlsx or on System admin > Self-test > Manual tests.

## 00-01

**Do:** Start EA Explorer from a clean restart and sign in as the Super Admin. Note the models and projects listed (Model Admin, Projects): every area's clean-up leaves them like this.

**Should happen:** The home page opens; the heartbeat is green.

## 00-02

**Do:** Connect your AI client to EA Explorer over MCP (docs/mcp.md: Claude Desktop or Claude Code, http://localhost/mcp, the development token from eax logins).

**Should happen:** The client lists the eaexplorer tools; asking 'list my models' answers with the models you noted.

## 00-03

**Do:** Clean up, when every area is done: take the eaexplorer server out of your AI client's settings; compare Model Admin and Projects with the lists you noted.

**Should happen:** The same models and projects as before you started: no '(NN ...)' test model or project is left.
