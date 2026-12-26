# Bangwid · Jasa Website & Landing Page

Website satu halaman untuk jasa pembuatan website dan landing page Bangwid (Widdi Yohand).

Alamat website: https://bangwid.pages.dev

## Isi repo

| Folder / file | Isi |
|---|---|
| `index.html` | Seluruh halaman: teks, tampilan (CSS), dan slideshow (JavaScript) |
| `assets/` | Gambar yang dipakai halaman: foto profil, screenshot karya, gambar pratinjau link, ikon |
| `robots.txt`, `sitemap.xml` | Petunjuk untuk Google: halaman mana yang dibaca dan di mana daftar halamannya |
| `CARA-ONLINE.md` | Panduan online lewat Cloudflare, ganti domain, ubah harga, nomor WA, FAQ, dan Google Search Console |
| `source/` | Foto asli (JPG) sebelum dikecilkan |
| `tools/build_assets.py` | Skrip yang membuat isi `assets/` dari `source/` |
| `tests/` | Tes otomatis untuk isi halaman, slideshow, tampilan HP, dan panduan |

Yang perlu online hanya `index.html` dan folder `assets/`.

## Membuat ulang gambar

```bash
pip install pillow
python3 tools/build_assets.py
```

Foto profil di website memakai versi tanpa latar, `source/bangwid-profil-cutout.png`, yang dibuat dari foto asli `source/bangwid-profil.jpg`. Kalau foto aslinya diganti, buat ulang versi tanpa latarnya dulu:

```bash
pip install "rembg[cpu]"
python3 tools/cutout_profile.py
```

Huruf untuk gambar pratinjau diambil dari `/usr/share/fonts/opentype/inter`. Ubah `FONTS` di skrip kalau letaknya berbeda di komputermu.

## Menjalankan tes

```bash
pip install pytest beautifulsoup4 playwright
python3 -m pytest tests -q
```

Tes browser memakai Google Chrome di `/usr/bin/google-chrome`. Ubah `executable_path` di `tests/conftest.py` kalau Chrome-mu ada di tempat lain.
