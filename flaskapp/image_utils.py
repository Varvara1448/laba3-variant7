import os
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')          # без графического интерфейса (для сервера)
import matplotlib.pyplot as plt


def reorder_channels(src_path: str, order: str, out_dir: str) -> str:
    """Переставляет каналы R, G, B согласно order (например, 'BGR')."""
    order = order.upper()
    if sorted(order) != ['B', 'G', 'R']:
        raise ValueError('Порядок должен быть перестановкой R, G, B')

    img = Image.open(src_path).convert('RGB')
    r, g, b = img.split()
    channels = {'R': r, 'G': g, 'B': b}
    new_img = Image.merge('RGB', [channels[c] for c in order])

    base = os.path.splitext(os.path.basename(src_path))[0]
    out_path = os.path.join(out_dir, f'{base}_{order}.png')
    new_img.save(out_path)
    return out_path


def save_histogram(src_path: str, out_path: str):
    """Гистограмма распределения цветов исходной картинки."""
    arr = np.array(Image.open(src_path).convert('RGB'))
    fig, ax = plt.subplots()
    for i, color in enumerate(['r', 'g', 'b']):
        ax.hist(arr[:, :, i].ravel(), bins=256, color=color, alpha=0.5)
    ax.set_title('Распределение цветов (исходное)')
    ax.set_xlabel('Интенсивность')
    ax.set_ylabel('Количество пикселей')
    fig.savefig(out_path)
    plt.close(fig)


def save_mean_profiles(src_path: str, vert_path: str, horiz_path: str):
    """Среднее значение цвета по вертикали и горизонтали."""
    arr = np.array(Image.open(src_path).convert('RGB'), dtype=float)
    vert = arr.mean(axis=1)    # (H, 3) — среднее по строкам
    horiz = arr.mean(axis=0)   # (W, 3) — среднее по столбцам

    fig, ax = plt.subplots()
    for i, color in enumerate(['r', 'g', 'b']):
        ax.plot(vert[:, i], color=color)
    ax.set_title('Среднее по вертикали')
    fig.savefig(vert_path)
    plt.close(fig)

    fig, ax = plt.subplots()
    for i, color in enumerate(['r', 'g', 'b']):
        ax.plot(horiz[:, i], color=color)
    ax.set_title('Среднее по горизонтали')
    fig.savefig(horiz_path)
    plt.close(fig)