import numpy as np
import matplotlib.pyplot as plt
import sys

def get_rgba_lut(cmap_name, n=256):
    """
    指定したColormapからRGBAのLUTを取得する。

    Parameters
    ----------
    cmap_name : str
        Colormap名 (例: 'viridis', 'turbo', 'jet')
    n : int
        取得する色数

    Returns
    -------
    ndarray
        shape = (n, 4)
        各列は [R, G, B, A]
        すべて0.0～1.0の範囲
    """
    cmap = plt.get_cmap(cmap_name)
    values = np.linspace(0.0, 1.0, n)
    rgba = cmap(values)
    return rgba

# main
if len(sys.argv) > 1:
  cmap_name = sys.argv[1]
else:
  cmap_name = "viridis"

rgba = get_rgba_lut(cmap_name)

with open(cmap_name+'.lut', 'w') as f:
  f.write('0.0 1.0\n')
  for i in range(256):
    f.write(f'{rgba[i][0]} {rgba[i][1]} {rgba[i][2]} {rgba[i][3]}\n')
    continue # end of for(i)

