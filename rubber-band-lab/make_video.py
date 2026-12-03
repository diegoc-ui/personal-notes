"""Builds a ~2:45 silent slideshow video (1920x1080) with captions; narrate it with video/script.md."""
import subprocess, os
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
font = lambda s, b=False: ImageFont.truetype(FB if b else F, s)
BG, ACC, TXT = (250, 248, 244), (138, 90, 28), (30, 30, 30)

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

def slide(out, title, img=None, bullets=(), caption=None, img_w=0.55):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 130], fill=ACC)
    d.text((70, 38), title, font=font(54, True), fill="white")
    x_text = 80
    if img:
        p = Image.open(img).convert("RGB")
        bw, bh = int(W * img_w), H - 230
        p.thumbnail((bw, bh))
        px = W - p.width - 70 if bullets else (W - p.width) // 2
        im.paste(p, (px, 160 + (bh - p.height) // 2))
        maxw = px - x_text - 50
    else:
        maxw = W - 2 * x_text
    y = 200
    for b in bullets:
        f = font(40)
        for k, line in enumerate(wrap(d, b, f, maxw - 40)):
            if k == 0: d.ellipse([x_text, y + 16, x_text + 14, y + 30], fill=ACC)
            d.text((x_text + 35, y), line, font=f, fill=TXT); y += 54
        y += 26
    if caption:
        d.rectangle([0, H - 80, W, H], fill=(40, 40, 40))
        d.text((W // 2, H - 40), caption, font=font(32), fill="white", anchor="mm")
    im.save(out)

P = "photos/"
S = [  # (seconds, args)
 (10, dict(title="Stress–Strain Behavior of Rubber Bands", img=P+"p10.jpg", img_w=0.45,
           bullets=["Fundamentals of the Behavior and Applications of Materials", "Evidence #2",
                    "Three bands tested to fracture: pink, brown and transparent"])),
 (16, dict(title="1. Measuring the bands", img=P+"p07.jpg",
           bullets=["Width and thickness with a vernier caliper",
                    "Initial length L₀ of the hanging loop",
                    "Two strands carry the load → A₀ = 2·w·t"],
           caption="Pink 5.33 mm²  ·  Brown 3.75 mm²  ·  Transparent 3.59 mm²")),
 (16, dict(title="2. Experimental setup", img=P+"p04.jpg",
           bullets=["Band looped over the rod of a support stand",
                    "Hooked masses hung from the bottom",
                    "Length measured with a tape after each load"])),
 (16, dict(title="3. Loading until fracture", img=P+"p05.jpg",
           bullets=["Mass increased in 50 g steps",
                    "Length recorded at every step",
                    "Continued until the band broke"],
           caption="Breaking mass: Pink 1600 g  ·  Brown 1900 g  ·  Transparent 1050 g")),
 (18, dict(title="4. Calculations",
           bullets=["Force:  F = m · g", "Engineering stress:  σ = F / A₀",
                    "Engineering strain:  ε = (L − L₀) / L₀",
                    "Example – pink band, 1 kg:  F = 9.81 N,  σ = 1.84 MPa,  ε = 409 %"])),
 (32, dict(title="5. Stress–strain curves", img="fig_all_bands.png", img_w=0.62,
           bullets=["Not a straight line – rubber does not follow Hooke's law",
                    "S-shape: stiff start → soft region → strain-hardening",
                    "Transparent: most stretch (≈ 690 %)",
                    "Brown: strongest (≈ 5 MPa)"])),
 (18, dict(title="6. Why the S-shape?", img="fig_tangent_modulus.png", img_w=0.58,
           bullets=["Middle: coiled polymer chains uncoil easily",
                    "End: chains fully extended and aligned → much stiffer",
                    "Then the band breaks"])),
 (18, dict(title="7. Results", img=P+"p01.jpg", img_w=0.3,
           bullets=["Pink:  572 % strain,  ≈ 2.9 MPa",
                    "Brown:  448 % strain,  ≈ 5.0 MPa",
                    "Transparent:  693 % strain,  ≈ 2.9 MPa",
                    "Initial modulus ≈ 1–2.5 MPa (very low stiffness)"])),
 (18, dict(title="8. Comments on the material",
           bullets=["Rubber is an elastomer: huge, reversible deformation",
                    "No yield point like metals – elastic until it breaks",
                    "Low stiffness, high toughness (≈ 7–8 MJ/m³)",
                    "Used in seals, tires, shock absorbers and bands",
                    "Thank you!"])),
]

os.makedirs("video/frames", exist_ok=True)
lst = []
for i, (sec, a) in enumerate(S):
    fn = f"video/frames/s{i:02d}.png"; slide(fn, **a); lst.append((fn, sec))
with open("video/frames/list.txt", "w") as f:
    for fn, sec in lst: f.write(f"file '{os.path.basename(fn)}'\nduration {sec}\n")
    f.write(f"file '{os.path.basename(lst[-1][0])}'\n")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "video/frames/list.txt",
                "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                "-movflags", "+faststart", "video/rubber_band_video.mp4"], check=True)
print("total seconds:", sum(s for s, _ in S))
