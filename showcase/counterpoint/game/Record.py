# object: Record
# depth: -90
# The Court Record, over everything: what's been found (a button each, made by the acts
# script), and the piece picked, read in full. When evidence is wanted (a statement
# being cross-examined, or the court asking), Present presents it.

# === draw_gui
cs = case_now()
rec = global_vars.record
if cs is not None and rec is not None:
    draw_set_alpha(0.9)
    draw_set_color(DEEP)
    draw_rect(0, 0, VIEW_W, VIEW_H)
    draw_set_alpha(1)
    title(60, 34, "Court Record", GOLD, 48)
    if can_present(cs):
        text(VIEW_W - 60, 50, "Pick the evidence, then Present it.", CORAL, 18, "right", None, NAME_FONT)
    elif rec.get("combine"):
        text(VIEW_W - 60, 50, f"Combine {case_of(cs)['evidence'][rec['combine']]['name']} with...?", CORAL, 18, "right",
             520, NAME_FONT)
    elif can_combine(cs) and case_of(cs).get("deductions"):
        got = len([1 for _, _, made in deductions(cs) if made])
        text(VIEW_W - 60, 50, f"Deductions made: {got} of {len(deductions(cs))}", DIM, 16, "right", None, NAME_FONT)
    if not cs["evidence"]:
        text(60, 120, "Nothing yet. Evidence goes here as you find it.", DIM, 18)
    pick = rec["pick"]
    if pick:
        e = case_of(cs)["evidence"][pick]
        panel(500, 110, VIEW_W - 46, VIEW_H - 96, 0.9, NAVY, TEAL)
        icon(e["icon"], 520, 130, 140)
        text(680, 136, e["name"], GOLD, 26, "left", VIEW_W - 46 - 700, NAME_FONT)
        text(522, 290, e["words"], INK, 19, "left", VIEW_W - 46 - 544)
