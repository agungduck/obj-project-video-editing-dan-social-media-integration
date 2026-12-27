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

## Video ganti laken (40 detik)

- `buat_video_laken.py`: membuat video dari klip di `bahan/`. Klip `4733` sampai `4757`, `4759`, dan `4768` berasal dari folder Drive "Ganti Laken" (`IMG_<nomor>.MOV`); `4616.mov` dari `IMG_4616.MOV`; `e4c.mov` dan `logo.png` seperti di atas.
- `gabung_audio_laken.py`: menggabungkan narasi dan musik ke video.

File videonya belum disimpan di repo ini karena menampilkan wajah orang dan repo ini publik.

## Video undangan laken baru (40 detik)

- `buat_undangan_laken.py`: hanya memakai klip dari folder Drive "Ganti Laken".
- `gabung_audio_undangan.py`: menggabungkan dubbing dan soundtrack sinematik.

## Dua video beda gaya: hard selling dan soft selling (40 detik)

- `buat_undangan_dua_gaya.py hard|soft <narasi.mp3> <musik>`: klip, teks, dan naskah berbeda untuk tiap gaya, lengkap dengan audionya.
- Font Anton dan Playfair Display (lisensi OFL, dari paket `@fontsource`) disimpan di `bahan/font/`.

## Menambah dubbing ke video jadi

- `tambah_dubbing.py`: menambah narasi, musik asli dipertahankan dengan volume lebih kecil.
- `teks_dubbing.py`: memasang teks yang mengikuti dubbing video "Laken new" (font Montserrat, OFL, di `bahan/font/`).

## Crew Pick: dapur

- `buat_crew_pick_dapur.py`: episode kru dapur (33 detik) dari klip "Footage Crew Pick", dengan dubbing, teks, dan musik. Font Kaushan Script (OFL) di `bahan/font/`.

## Menu kopi

- `buat_video_kopi.py`: video menu kopi (31 detik) dari klip "Mentahan Video", dengan dubbing, teks, dan musik.

## Menu Totono

- `buat_menu_totono.py`: video animasi menu kafe Totono (38 detik) dari foto makanan di PDF "Buku Menu", dengan dubbing, teks, dan musik. Mode `cek <hasil.png> <detik>...` membuat gambar contoh tanpa merender penuh.
