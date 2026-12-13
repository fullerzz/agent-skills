<%*
const kind = "run";
// REQUEST
const entries = (heading, value) => {
    if (!data.trail || !value) return section(heading, value);
    tR += "\n## " + heading + "\n\n";
    for (const item of value.split("\n")) tR += "- " + text(item) + "\n";
};
entries("Attention", data.flags || "No flags");
section("Review coverage", data.coverage);
section("Outcome", data.outcome);
section("Next action", data.next);
entries("Decisions", data.decisions);
entries("Reversals", data.reversals);
entries("Evidence", data.evidence);
section("Audited trail", data.trail);
section("Supersedes review", data.review_id);
%>
