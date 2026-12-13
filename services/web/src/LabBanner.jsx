// The Lab's strip under the top bar (Release 19, D1171): this is EA Explorer to try, in a GitHub Codespace on the person's
// own account; what to do first, and a reminder to delete the codespace when done (it keeps using their free storage).
export function LabBanner() {
  return (
    <div className="admin-banner level-info lab-banner" role="status">
      <span className="admin-banner-word"><span aria-hidden="true">🧪</span> The Lab:</span>{" "}
      <span>EA Explorer to try, with the Protea Insurance sample data. Greyed items say "Not available in the Lab".
        Start with the <a href="/site/tutorials/index.html" target="_blank" rel="noopener">tutorials ↗</a> or
        the <a href="/site/videos.html" target="_blank" rel="noopener">videos ↗</a>. When you are done, delete this
        codespace on GitHub (it keeps using your free storage until you do).</span>
    </div>
  );
}
