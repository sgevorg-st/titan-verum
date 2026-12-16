#!/usr/bin/env python3
"""Re-draws every st-tech diagram from its generator and embeds it in its page. Same input, same picture.
  python3 jobs/tech-map/build.py           write pages
  python3 jobs/tech-map/build.py --check   exit 1 if any page differs from its generator
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
# (generator, args) -> page. Execution pages on the desk reuse a brain generator with a focus flag.
PAGES = {("l0.py",): "brain/st-tech/l0-landscape.md", ("l1.py",): "brain/st-tech/l1-platforms.md", ("identity.py",): "brain/st-tech/l2-identity.md",
         ("ai.py",): "brain/st-tech/l2-ai.md", ("delivery.py",): "brain/st-tech/l3-titanlens-delivery.md",
         ("titanlens.py",): "brain/st-tech/l3-titanlens.md", ("agentos.py",): "brain/st-tech/l3-agentos.md", ("ais.py",): "brain/st-tech/l3-ais.md",
         ("../product-map/f0.py",): "brain/st-product/f0-experiences.md",
         ("../product-map/f1.py","titanlens"): "brain/st-product/f1-titanlens.md",
         ("../product-map/f2.py","email"): "brain/st-product/f2-titanlens-email.md",
         ("../product-map/f1.py","atlas"): "brain/st-product/f1-atlas.md", ("../product-map/f2.py","ask"): "brain/st-product/f2-atlas-ask.md",
         ("../product-map/f1.py","atlas2"): "brain/st-product/f1-atlas-by-persona.md",
         ("../product-map/f1_max.py",): "brain/st-product/f1-max.md"}
bad = 0
for (gen, *args), page in PAGES.items():
    svg = subprocess.run([sys.executable, os.path.join(HERE, gen), *args], capture_output=True, text=True, check=True).stdout.strip()
    p = os.path.join(ROOT, page)
    if not os.path.exists(p): print("missing", page); continue
    s = open(p).read()
    i = s.index('<div class="diagram">'); j = s.index("</svg></div>", i) + len("</svg></div>") if "</svg></div>" in s[i:] else s.index("</div>", i) + len("</div>")
    if s[i:j] == svg:
        print("same   ", page); continue
    bad += 1
    if "--check" in sys.argv:
        print("DIFFERS", page)
    else:
        open(p, "w").write(s[:i] + svg + s[j:]); print("updated", page)
sys.exit(1 if bad and "--check" in sys.argv else 0)
