// Bundled into each template at install time. The filename selects a single request.
const fs = require("fs");
const path = require("path");
const target = tp.config.target_file;
const id = target.basename.split(" ").pop();
if (!/^[0-9a-f]{32}$/.test(id)) throw Error("Missing zstack operation ID");
const request = path.join(require("os").tmpdir(), "zstack-" + id, "request.json");
const data = JSON.parse(fs.readFileSync(request, "utf8"));
if (data.schema !== 1 || data.kind !== kind || data.id !== id ||
    data.vault !== tp.app.appId || data.file !== target.path ||
    data.root !== fs.realpathSync(tp.app.vault.adapter.getBasePath()) ||
    !Number.isFinite(data.expires) || Date.now() >= data.expires ||
    typeof data.attention !== "boolean") throw Error("Invalid or expired zstack request");
const text = value => {
    if (typeof value !== "string" || !value.trim()) throw Error("Missing note field");
    return value.replace(/[\r\n]+/g, " ").replace(/[&<>\[\]\x60*_\\|~$%#]/g,
        c => "&#" + c.charCodeAt(0) + ";");
};
const section = (heading, value) => {
    if (value) tR += "\n## " + heading + "\n\n" + text(value) + "\n";
};
tR += "---\nzs_schema: 1\n";
for (const key of ["kind", "id", "project", "created", "status", "branch", "head"]) {
    if (data[key] != null) {
        const field = JSON.stringify(data[key]).replace(/[<>\[\]%]/g,
            c => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0"));
        tR += "zs_" + key + ": " + field + "\n";
    }
}
tR += "zs_attention: " + data.attention + "\n---\n\n# " + text(data.title) + "\n";
for (const link of [data.projectNote, data.related]) {
    if (!link) continue;
    if (!/^[\p{L}\p{N} _/-]+\.md$/u.test(link) ||
        tp.app.vault.getAbstractFileByPath(link)?.extension !== "md") throw Error("Invalid note link");
    tR += "\n[[" + link.slice(0, -3) + "]]\n";
}
