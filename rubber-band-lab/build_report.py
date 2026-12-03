import csv
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

rows = list(csv.reader(open("results.csv")))[1:]
by = {}
for r in rows: by.setdefault(r[0], []).append(r)

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
for s in doc.sections: s.left_margin = s.right_margin = Cm(2.2)

def P(text, bold=False, italic=False, align=None, size=None):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if align: p.alignment = align
    return p
def bullets(items):
    for t in items: doc.add_paragraph(t, style="List Bullet")
def fig(path, caption, w=15):
    doc.add_picture(path, width=Cm(w)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    P(caption, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=9.5)
def table(header, data, widths=None):
    t = doc.add_table(rows=1, cols=len(header)); t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(9)
    for row in data:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; rr = cells[i].paragraphs[0].add_run(str(v)); rr.font.size = Pt(9)
            cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()

# ---------- Title ----------
P("Fundamentals of the Behavior and Applications of Materials", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=13)
P("Evidence #2 – Stress–Strain Characteristics of Rubber Bands", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=17)
P("Team members: ____________________________     Date: ______________", align=WD_ALIGN_PARAGRAPH.CENTER)

doc.add_heading("1. Objective", 1)
P("To obtain the stress–strain curves of three different rubber bands (pink, brown and transparent) by hanging "
  "progressively larger masses from them until fracture, and to use the curves to compare their stiffness, "
  "extensibility, strength and toughness, relating the behavior to the molecular structure of elastomers.")

doc.add_heading("2. Theoretical background", 1)
P("Engineering stress is the applied force divided by the original cross-sectional area, and engineering strain is "
  "the change in length divided by the original length:")
P("σ = F / A₀ = m·g / A₀            ε = ΔL / L₀ = (L − L₀) / L₀", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
P("Rubber is an elastomer: a network of long, coiled polymer chains joined by a few cross-links (vulcanization). "
  "Unlike metals, it does not follow Hooke's law except at very small strains, it can stretch several hundred percent "
  "and recover, and its elasticity is mainly entropic – stretching uncoils and aligns the chains, reducing their "
  "disorder. The typical rubber curve is therefore S-shaped: stiff at the very beginning, then a long soft region "
  "where chains uncoil easily, and finally a strain-hardening region where the chains are almost fully extended "
  "(and, in natural rubber, crystallize under strain) until the band breaks.")
P("Because rubber is nearly incompressible (Poisson's ratio ≈ 0.5), its cross-section shrinks a lot when it stretches. "
  "Assuming constant volume, the true stress can be estimated as σ_true = σ·(1 + ε).")

doc.add_heading("3. Materials", 1)
bullets(["3 rubber bands: pink, brown (café) and transparent/amber",
         "Universal support stand with clamp and horizontal metal rod",
         "Slotted/hooked mass set (20 g to 1 kg pieces, combined up to 1.9 kg)",
         "Measuring tape (resolution 1 mm) and vernier caliper (resolution 0.02 mm)",
         "Lab balance to verify the masses"])

doc.add_heading("4. Procedure", 1)
for i, t in enumerate([
    "The width and thickness of each band were measured with the vernier caliper (cross-section).",
    "The band was looped over the horizontal rod of the stand and its unloaded length L₀ was measured.",
    "A hooked mass was hung from the bottom of the loop and the new length L was measured with the tape.",
    "The load was increased in 50 g steps (larger steps for part of the brown band) and L recorded each time.",
    "Loading continued until the band broke; the mass at fracture was recorded."], 1):
    doc.add_paragraph(t, style="List Number")
fig("photos/p04.jpg", "Figure 1. Measuring the length of the loaded band with the measuring tape.", 8)
fig("photos/p07.jpg", "Figure 2. Measuring the band cross-section with the vernier caliper.", 8)

doc.add_heading("5. Raw data", 1)
table(["Band", "Width (cm)", "Thickness (cm)", "L₀ (cm)", "Load-bearing area A₀ = 2·w·t (mm²)", "Breaking mass (g)"],
      [["Pink", 0.154, 0.173, 5.15, "5.33", 1600], ["Brown", 0.134, 0.140, 7.232, "3.75", 1900],
       ["Transparent", 0.138, 0.130, 4.440, "3.59", 1050]])
P("Note on the area: the band hangs as a closed loop, so the load is shared by two strands. The load-bearing "
  "area is therefore twice the area of one strand (A₀ = 2·w·t). Using a single strand would double every stress value.",
  italic=True, size=10)

doc.add_heading("6. Calculations", 1)
P("Sample calculation – pink band at 1000 g:", bold=True)
bullets(["F = m·g = 1.000 kg × 9.81 m/s² = 9.81 N",
         "A₀ = 2 × 1.54 mm × 1.73 mm = 5.33 mm² = 5.33 × 10⁻⁶ m²",
         "σ = 9.81 N / 5.33 mm² = 1.84 N/mm² = 1.84 MPa",
         "ε = (26.2 − 5.15) / 5.15 = 4.09  →  409 %",
         "σ_true ≈ 1.84 × (1 + 4.09) = 9.37 MPa"])
P("The complete tables are below (also in the attached spreadsheet rubber_band_stress_strain.xlsx, which contains "
  "the formulas).")
for n in ["Pink", "Brown", "Transparent"]:
    P(f"Table – {n} band", bold=True)
    table(["Mass (g)", "F (N)", "L (cm)", "ΔL (cm)", "ε (%)", "σ (MPa)", "σ_true (MPa)"],
          [[r[1] + (" *" if r[9] == "estimated" else ""), f"{float(r[2]):.3f}", r[3], f"{float(r[4]):.2f}", r[6], f"{float(r[7]):.3f}", f"{float(r[8]):.2f}"]
           for r in by[n]])
    if n == "Brown":
        P("The original brown-band readings for 150–950 g were crossed out in the notebook, so that range was "
          "re-measured in a repeat test with a band of the same type. Because it is a different run, the 950 g "
          "reading (35.2 cm) is slightly longer than the 1000 g reading of the first run (34.05 cm).", italic=True, size=10)

doc.add_heading("7. Results", 1)
fig("fig_all_bands.png", "Figure 3. Engineering stress–strain curves of the three bands. × = last reading before fracture.")
fig("fig_pink.png", "Figure 4. Pink band: engineering and true stress.", 13)
fig("fig_transparent.png", "Figure 5. Transparent band: engineering and true stress.", 13)
fig("fig_brown.png", "Figure 6. Brown band (150–950 g from the repeat test).", 13)
fig("fig_tangent_modulus.png", "Figure 7. Local slope of the curve (tangent modulus) vs strain.", 13)

table(["Property", "Pink", "Brown", "Transparent"], [
    ["Initial modulus E₀ (ε ≤ 25 %)", "≈ 0.8 MPa", "≈ 2.5 MPa*", "≈ 0.9 MPa"],
    ["Strain at last reading", "572 %", "448 %", "693 %"],
    ["Engineering stress at last reading", "2.85 MPa", "4.71 MPa", "2.73 MPa"],
    ["Estimated tensile strength (breaking load / A₀)", "≈ 2.9 MPa", "≈ 5.0 MPa", "≈ 2.9 MPa"],
    ["Breaking force", "15.7 N", "18.6 N", "10.3 N"],
    ["Estimated true stress at break", "≈ 19 MPa", "≈ 26 MPa", "≈ 22 MPa"],
    ["Toughness (area under σ–ε curve)", "≈ 7.6 MJ/m³", "≈ 7.8 MJ/m³*", "≈ 7.4 MJ/m³"],
])
P("* The 150–950 g range comes from a repeat test with a second band of the same type.", italic=True, size=9.5)

doc.add_heading("8. Discussion", 1)
P("Shape of the curves.", bold=True)
P("None of the bands shows a straight Hookean line over the test. All three bands show the classic S-shaped elastomer curve (Figure 7): the slope is relatively high for the first ~25 % of strain, "
  "drops to a minimum around 150–250 % strain where adding 50 g produced the largest elongations (up to 3 cm per step "
  "in the transparent band), and then rises again strongly above ~450 % strain, where each 50 g step only added "
  "0.3–0.5 cm. This final strain-hardening is caused by the polymer chains reaching their full extension and aligning "
  "(strain-induced crystallization in natural rubber). Fracture happened shortly after this stiffening region began.")
P("Comparison of the bands.", bold=True)
bullets([
    "Transparent band: the most extensible (≈ 690 % before fracture) and the softest in the middle region, but it "
    "carried the smallest load (1 kg) because it has the smallest cross-section.",
    "Pink band: the largest cross-section, so it carried a large force (1.55 kg), but its stress at break (≈ 2.9 MPa) "
    "is about the same as the transparent band – the material strength is similar; the thicker band simply has more "
    "area. This shows why we compare stress and not force.",
    "Brown band: it held the largest mass (1.8 kg) with a small cross-section, giving the highest strength "
    "(≈ 5 MPa), the highest curve over the whole range and the steepest final region, i.e., the stiffest and strongest material, with lower elongation (≈ 450 %). "
    "This suggests a more highly cross-linked or different rubber compound.",
])
P("Elastic behavior and recovery.", bold=True)
P("At low loads the bands returned to their original length when unloaded, as expected for an elastomer. There is no "
  "clear yield point like in metals: rubber does not yield plastically, it stays (mostly) elastic until it ruptures. "
  "The broken pieces (Figure 8) recovered almost their original length and kept the curved shape of the loop, with little "
  "permanent set. Rubber also shows hysteresis (energy lost as heat when loading/unloading), which we did not measure.")
fig("photos/p10.jpg", "Figure 8. The three bands after fracture.", 7)
P("Comparison with typical values.", bold=True)
P("Commercial rubber bands typically have an initial modulus of about 1–3 MPa, elongation at break of 500–800 % and "
  "engineering tensile strength of a few MPa (true stress at break of tens of MPa). Our values (E₀ ≈ 0.8–2.5 MPa, "
  "ε_break ≈ 450–690 %, σ ≈ 2.9–5 MPa) are in this range.")

doc.add_heading("9. Sources of error", 1)
bullets([
    "Reading the tape on a moving/swinging mass and parallax error (the tape is held by hand, not fixed).",
    "Measurement of L₀: a slightly slack or slightly stretched band changes all strains (the brown band's very small "
    "strain at 50 g suggests L₀ may have been measured slightly stretched).",
    "Rubber is viscoelastic: the length keeps increasing (creep) after each mass is added, so results depend on how "
    "long we waited before reading.",
    "The cross-section was measured once; bands are not perfectly uniform, and the area shrinks during stretching "
    "(engineering stress underestimates the real stress).",
    "Stress concentration where the band wraps around the rod and the hook, which can make it break earlier.",
    "The brown band's 150–950 g range was measured in a repeat test with a second band; small differences between "
    "bands and runs explain the step at 950→1000 g (35.2 cm vs 34.05 cm).",
])

doc.add_heading("10. Conclusions", 1)
bullets([
    "Rubber bands show a non-linear, S-shaped stress–strain curve: an initial stiff region, a long soft region where "
    "chains uncoil, and strain-hardening before fracture.",
    "They are extremely extensible (450–690 % strain) but have low stiffness (≈ 1 MPa) and low engineering strength "
    "(3–5 MPa) compared with metals or rigid polymers.",
    "Comparing stress instead of force shows that the pink and transparent bands are made of materials of similar "
    "strength, while the brown band is a stiffer and stronger compound.",
    "These properties – large reversible deformation, high toughness and low modulus – are why elastomers are used for "
    "bands, seals, tires, shock absorbers and flexible connectors.",
])


doc.add_page_break()
doc.add_heading("Appendix A – Photographic evidence", 1)
PHOTOS = [
    ("p03.jpg", "A1. Brown band before testing."),
    ("p07.jpg", "A2. Measuring the cross-section with the vernier caliper."),
    ("p04.jpg", "A3. Measuring the loaded length with the measuring tape."),
    ("p05.jpg", "A4. Loading the band with combined masses."),
    ("p08.jpg", "A5. Band looped over the horizontal rod of the stand."),
    ("p09.jpg", "A6. Checking the hanging band with the caliper."),
    ("p01.jpg", "A7. Pink band after fracture."),
    ("p06.jpg", "A8. Pink band after fracture (laid as a loop)."),
    ("p02.jpg", "A9. Brown band after fracture."),
    ("p10.jpg", "A10. The three bands after fracture."),
    ("p11.jpg", "A11. Notebook – pink band data."),
    ("p12.jpg", "A12. Notebook – brown band data (first run)."),
    ("p13.jpg", "A13. Notebook – transparent band data."),
]
grid = doc.add_table(rows=0, cols=2); grid.alignment = WD_TABLE_ALIGNMENT.CENTER
for k in range(0, len(PHOTOS), 2):
    cells = grid.add_row().cells
    for c, (f, cap) in zip(cells, PHOTOS[k:k+2]):
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture("photos/" + f, height=Cm(9))
        q = c.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = q.add_run(cap); r.italic = True; r.font.size = Pt(9)
doc.add_page_break()
doc.add_heading("Appendix B – Video script (≈ 2:45)", 1)
for t, txt in [
    ("0:00–0:20  Intro", "Show the three bands. \"In this experiment we measured the stress–strain behavior of three "
     "rubber bands: pink, brown and transparent, by hanging weights until they broke.\""),
    ("0:20–0:50  Setup and measurements", "Show the caliper on the band and the stand. \"First we measured the width and "
     "thickness with a vernier caliper and the initial length L₀. The band hangs as a loop, so two strands carry the load.\""),
    ("0:50–1:20  Loading", "Clip of adding weights and reading the tape. \"We added 50 g at a time and measured the new "
     "length each time, until the band broke.\" Show a fracture clip and the broken pieces."),
    ("1:20–1:45  Calculations", "Show the formulas on screen. \"Stress is force over original area, σ = mg/A₀; strain is "
     "ΔL/L₀. For example, the pink band at 1 kg had 1.84 MPa and 409 % strain.\""),
    ("1:45–2:30  Curve and highlights", "Show Figure 3. \"The curves are not straight lines: they are S-shaped. At first "
     "the rubber is stiff, then it stretches very easily as the chains uncoil, and at the end it becomes much stiffer as "
     "the chains align, until it breaks. The transparent band stretched almost 700 %, the pink one 570 %, and the brown "
     "one was the strongest at about 5 MPa.\""),
    ("2:30–2:50  Comments on the material", "\"Rubber is an elastomer: very low stiffness, huge reversible deformation and "
     "no yield point like metals. That is why it is used for seals, tires and shock absorption. Thanks!\""),
]:
    p = doc.add_paragraph(); r = p.add_run(t + ": "); r.bold = True; p.add_run(txt)

doc.save("Rubber_Band_Stress_Strain_Report.docx")
print("ok")
