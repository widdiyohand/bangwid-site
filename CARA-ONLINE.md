# Cara meng-online-kan website Bangwid

## Di mana kodenya

Semua file website ada di repo GitHub `widdiyohand/bangwid-site`. Cloudflare mengambil website dari repo itu. Setiap perubahan yang disimpan (commit) ke repo otomatis online dalam 1–2 menit, tanpa upload manual.

Yang benar-benar tampil sebagai website hanya `index.html` dan folder `assets/`. Folder lain (`tests/`, `tools/`, `source/`) adalah alat bantu dan tidak mengubah tampilan.

## Menyambungkan Cloudflare ke GitHub (sudah beres)

Langkah ini sudah dilakukan: project Pages `bangwid` di Cloudflare sudah tersambung ke repo `bangwid-site`, dan websitenya online di `https://bangwid.pages.dev`. Langkah di bawah hanya untuk kalau suatu saat project-nya perlu dibuat ulang.

Pastikan memilih tab **Pages**. Kalau lewat jalur Workers, yang terbuat adalah Worker dengan alamat `...workers.dev`, bukan `bangwid.pages.dev`.

1. Masuk ke dashboard Cloudflare, lalu buka halaman **Workers & Pages**.
2. Pilih **Create application**, buka tab **Pages**, lalu pilih **Import an existing Git repository**.
3. Kalau diminta, sambungkan akun GitHub-mu dan izinkan Cloudflare membaca repo `bangwid-site`.
4. Pilih repo `bangwid-site`, lalu **Begin setup**.
5. **Project name:** ganti jadi `bangwid`. Nama yang terisi otomatis adalah `bangwid-site`, dan itu akan membuat alamatnya menjadi `bangwid-site.pages.dev`.
6. Isi pengaturan build:
   - **Production branch:** `main`
   - **Framework preset:** None
   - **Build command:** kosongkan
   - **Build output directory:** `/`
7. Pilih **Save and Deploy**. Setelah selesai, websitemu bisa dibuka di `bangwid.pages.dev`.

Nama tombol di dashboard Cloudflare kadang berubah. Kalau ada yang tidak sama, cari pilihan yang intinya "Pages" dan "sambungkan ke Git".

Untuk sementara website ini memakai alamat gratis dari Cloudflare, yaitu `https://bangwid.pages.dev`. Alamat ini sudah dipasang di dalam file (ada 5 tempat). Gambar pratinjau link di WhatsApp dan Facebook juga mengambil gambarnya dari alamat ini.

## Kalau alamat dari Cloudflare bukan bangwid.pages.dev

Kalau nama `bangwid` sudah dipakai orang lain, Cloudflare akan memberi alamat lain, misalnya `bangwid-abc.pages.dev`. Alamat yang sebenarnya terlihat di halaman project setelah selesai. Kalau berbeda, gambar pratinjau link tidak akan muncul sampai alamatnya diganti:

1. Buka `index.html`, lalu cari `https://bangwid.pages.dev` (ada 5 tempat): 4 baris di bawah catatan "Domain:" dan 1 di catatan itu sendiri.
2. Ganti semuanya dengan alamat dari Cloudflare, lalu simpan perubahannya (lihat bagian "Menyimpan perubahan").
3. Gambar pratinjau (`assets/og-bangwid.jpg`) bertuliskan "bangwid.pages.dev". Minta saja ke saya untuk dibuat ulang.

Lakukan ini sebelum membagikan link ke orang lain, karena WhatsApp menyimpan pratinjau yang sudah pernah tampil.

## Nanti kalau sudah punya domain sendiri

1. Di project `bangwid` di Cloudflare, buka **Custom domains**, lalu tambahkan domainmu (misalnya `bangwid.com`). Tambahkan juga versi `www.` supaya dua-duanya bisa dibuka.
2. Kalau domainnya dibeli di Cloudflare, sambungannya otomatis.
3. Kalau dibeli di tempat lain, alamat tanpa "www" (seperti `bangwid.com`) biasanya mengharuskan pengaturan nameserver domain dipindah ke Cloudflare. Cloudflare akan menampilkan dua alamat nameserver. Masukkan keduanya di tempat kamu membeli domain, lalu tunggu sampai aktif (bisa beberapa jam).
4. Setelah domain aktif, ganti `https://bangwid.pages.dev` di 5 tempat tadi dengan domainmu (misalnya `https://bangwid.com`), lalu simpan perubahannya. Minta saya membuat ulang gambar pratinjaunya juga.

Alamat `bangwid.pages.dev` tetap bisa dibuka setelah domain tersambung, jadi link lama yang sudah dibagikan tidak mati.

## Mengubah isi

Semua teks ada di `index.html`. Pakai fitur cari (Ctrl+F). Ganti **semua** tempat yang ditemukan, termasuk yang ada di bagian atas file, karena teks di sana yang muncul di pratinjau link WhatsApp dan Google.

- **Harga landing page:** cari `Rp750.000` (ada 4 tempat): 2 di bagian atas file (deskripsi untuk Google dan WhatsApp), 1 di kotak bento atas, dan 1 di kartu paket. Harga coretnya `Rp1.500.000` (ada 2 tempat), ada di dalam tag `<s>`. Kalau besar diskonnya berubah, ganti juga label `Hemat 50%` (ada 2 tempat).
- **Harga company profile:** `Rp2.500.000` (ada 1 tempat), coretnya `Rp3.500.000` (ada 1 tempat), labelnya `Hemat Rp1 juta` (ada 1 tempat).
- **Harga website custom:** `Rp5.000.000` (ada 1 tempat).
- **Harga tambahan fitur:** `Rp300.000` (ada 3 tempat): di bawah kartu paket dan di dua jawaban FAQ.
- **FAQ:** cari `id="faq"`. Setiap pertanyaan ada dalam satu baris `<div class="faq-item">`.
- **Nomor WhatsApp:** nomor ini ditulis dalam dua bentuk. Untuk link chat, cari `6285888883091` (ada 6 tempat). Untuk tulisan yang terlihat pengunjung, cari `0858-8888-3091` (ada 1 tempat), yaitu di tombol bagian bawah. Nomor ini juga tertulis di gambar pratinjau, jadi minta saya membuat ulang gambarnya.

## Menyimpan perubahan supaya online

Cara paling mudah, langsung dari browser:

1. Buka repo `bangwid-site` di github.com, lalu klik file `index.html`.
2. Klik ikon pensil (Edit), lalu ubah teksnya. Fitur cari (Ctrl+F) juga bisa dipakai di sini.
3. Klik **Commit changes**, lalu klik **Commit changes** sekali lagi di jendela yang muncul.
4. Dalam 1–2 menit, perubahan sudah online. Progresnya bisa dilihat di project `bangwid` di Cloudflare, pada bagian **Deployments**.

Kamu juga bisa minta ke saya: saya ubah, saya tes, lalu saya simpan ke repo.

## Menambah testimoni nanti

Bagian testimoni sengaja belum ditampilkan sampai ada kutipan asli dari klien. Kalau sudah ada, kirim kutipan, nama, dan nama usahanya ke saya, nanti saya pasangkan dengan gaya yang sama.

## Setelah online

Coba bagikan link-nya ke chat WhatsApp-mu sendiri untuk mengecek pratinjaunya. Kalau gambarnya belum muncul, tunggu beberapa menit lalu coba lagi, karena WhatsApp menyimpan pratinjau lama untuk sementara.

Klik juga ketiga tombol "Lihat website live" di bagian portofolio untuk memastikan semua karyamu masih bisa dibuka.
