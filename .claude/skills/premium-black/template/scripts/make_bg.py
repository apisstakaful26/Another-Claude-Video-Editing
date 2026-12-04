# Reference-type background: a few big thick light-grey contour loops (level lines, like charge levels) + a blurred
# cool-blue glow copy. Not a copy of the reference pattern, only its type. 3840x2160 transparent PNGs.
import numpy as np, scipy.ndimage as nd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image, ImageFilter
rng = np.random.default_rng(23)
z = nd.gaussian_filter(rng.standard_normal((216, 384)), 30); z = (z - z.min()) / (z.max() - z.min())
def draw(lw, rgba, out, levels):
    fig = plt.figure(figsize=(38.4, 21.6), dpi=100); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off'); fig.patch.set_alpha(0)
    ax.contour(z, levels=levels, colors=[rgba], linewidths=lw)
    ax.set_xlim(0, 383); ax.set_ylim(215, 0)
    fig.savefig(out, transparent=True, dpi=100); plt.close(fig)
lv = np.linspace(0.14, 0.86, 8)
draw(2.3, (0.86, 0.87, 0.90, 0.26), 'hf/assets/img/contour_lines.png', lv)
draw(40, (0.62, 0.64, 0.70, 0.9), 'build/_glow_src.png', lv[::2])
im = Image.open('build/_glow_src.png').convert('RGBA').filter(ImageFilter.GaussianBlur(60))
im.putalpha(im.split()[3].point(lambda v: int(v * 0.30))); im.save('hf/assets/img/contour_glow.png')
print('ok')
