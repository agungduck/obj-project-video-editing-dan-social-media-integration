# Video promo Ombilliard Jogja

Video vertikal 1080x1920, 17 detik, tanpa musik.

- `hasil/ombilliard-promo.mp4`: versi dengan teks
- `hasil/ombilliard-promo-tanpa-teks.mp4`: versi tanpa teks, untuk diedit di CapCut atau Canva
- `caption.md`: caption Instagram, TikTok, Threads, dan Facebook
- `buat_video.py`: skrip pembuat kedua video

## Membuat ulang

Perlu ffmpeg, Python 3 dengan `numpy` dan `Pillow`, serta font Inter di `/usr/share/fonts/opentype/inter/`.

Rekaman mentah tidak ada di repo ini. Unduh dari Google Drive ke folder `bahan/` dengan nama berikut:

| Nama di `bahan/` | File di Drive |
|---|---|
| `e4c.mov` | `copy_1E4C514D-34A8-4449-8A10-3D75C7D9401A.mov` |
| `4627.mov` | `IMG_4627.MOV` |
| `4443.mov` | `IMG_4443.MOV` |
| `4517.mov` | `IMG_4517.MOV` |
| `4732.mov` | `IMG_4732.MOV` |
| `logo.png` | `Logo Ombilliard.png` |

Lalu jalankan `python3 buat_video.py`.
