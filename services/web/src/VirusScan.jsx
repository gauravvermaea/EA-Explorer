// Virus scanning on the file screens (D1236; owner, 18 Dec 2026, 19:33: "On the file screens show a logo its been
// scanned by clam av when it has been done"; "with warning that the container is off"): a shield on a file whose newest
// version ClamAV checked, and a warning above the files while scanning is switched off (System Admin › Services).
import { fmtDateTime } from "./fmt";

export function ScannedMark({ by, at }) {
  if (!by) return null;
  return <span className="scanned-mark" title={`Checked for viruses by ${by}${at ? `, ${fmtDateTime(at)}` : ""}`}
    aria-label="Scanned by ClamAV">🛡 Scanned by ClamAV</span>;
}

export function VirusScanOff({ scan }) {
  if (!scan || scan.on) return null;
  return <p className="small status warn virus-scan-off">⚠ Virus scanning is switched off: uploaded files are not checked for
    viruses. An IT Admin switches it on under System Admin › Services › Virus scan.</p>;
}
