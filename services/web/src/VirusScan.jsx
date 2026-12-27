// Virus scanning on the file screens (D1236; owner, 18 Dec 2026, 19:33: "On the file screens show a logo its been
// scanned by clam av when it has been done"; "with warning that the container is off"): a shield on a file whose newest
// version ClamAV checked, and a warning above the files while scanning is switched off (System Admin › Services).
import { fmtDateTime } from "./fmt";

export function ScannedMark({ by, at }) {
  if (!by) return null;
  return <span className="scanned-mark" title={`Checked for viruses by ${by}${at ? `, ${fmtDateTime(at)}` : ""}`}
    aria-label="Scanned by ClamAV">🛡 Scanned by ClamAV</span>;
}

// switched off by someone (the ClamAV container or the check of uploads): no banner (owner, 27 Dec 2026, 06:42: "if clamav
// has stopped because the user has stopped it, please do not show the red banner"; D1292)
export function VirusScanOff({ scan }) {
  if (!scan || scan.on || scan.chosen) return null;
  return <p className="small status warn virus-scan-off">⚠ Virus scanning is switched off: uploaded files are not checked for
    viruses. An IT Admin switches it on under System Admin › Settings › Antivirus.</p>;
}
