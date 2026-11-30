// System Admin > Tools > Setup (Release 6.6, D750; reworked 18 Nov 2026, D772; the deploy page itself since 30 Nov 2026,
// D1028). Owner, 21:16: "can the tools -> Setup be in line with our deployment page and viceversa. The two need to be in
// sync ... we should have wizard thingy here. Overall both need to be identical and show full aspects. Both should link to
// guides where applicable". So this tab shows the deploy repository's page, the same file (made by tools/deploy_repo.py
// --web into public/deploy/ from deploy/repo/index.html): its wizards that write a script for a case (installs, backups,
// DR, upgrades, the cloud, commands, Jenkins, the Docker console, tests) and the setup guides (eaxcli/setup.py's, the
// same as eax setup <guide>, Jenkins' setup pipeline and docs/guides), each with your values filled into its commands.
// Nothing runs from here (the owner, 18 Nov 2026, 12:29: "There should be no run it. Just document").
import { can } from "./auth";

export const DEPLOY_PAGE = "/deploy/index.html";
export const DEPLOY_PAGE_ONLINE = "https://gauravvermaea.github.io/EA-Explorer-Deploy/";

export default function SetupGuides() {
  if (!can("system.operate")) return <p className="quiet">Setup is for IT Admins and Super Admins.</p>;
  return (
    <div className="setup-deploy">
      <p className="quiet small">The deploy page, the same as the deploy repository's (<a href={DEPLOY_PAGE_ONLINE} target="_blank"
        rel="noopener noreferrer">open it there</a>, or <a href={DEPLOY_PAGE} target="_blank" rel="noopener noreferrer">in a tab of
        its own</a>): a script made for your case, and the setup guides with your values filled into every command. Nothing runs
        from here. The guides are also <code>eax setup &lt;guide&gt;</code> on the machine and the <code>setup</code> pipeline in
        Jenkins.</p>
      <iframe className="setup-deploy-frame" src={DEPLOY_PAGE} title="Deploy, run and recover: the deploy page and the setup guides" />
    </div>
  );
}
