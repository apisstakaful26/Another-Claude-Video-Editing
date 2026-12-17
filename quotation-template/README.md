# Template Sebut Harga (PruBSN)

Warna & design: merah #d8343a, teal #2f8f99, A4 2 muka surat, font Inter/Arial.

## Cara guna
1. Salin `data/contoh_asas360.json` → `data/<nama_baru>.json`
2. Tukar data pelanggan, pelan, sumbangan, manfaat, jadual perubatan, nilai tunai.
   - Buang blok `perubatan` atau `nilaiTunai` kalau pelan tak ada.
   - Baris `sumbangan`: `"jenis": "sub"` = subtotal kelabu, `"jenis": "total"` = jalur merah.
   - `"rowspan": 3` + `"rm": null` pada 2 baris bawah = gabung sel "termasuk".
3. `node render.js data/<nama_baru>.json`
4. Hasil dalam `output/`: PDF + JPG setiap muka surat (untuk WhatsApp).

Info agen (nama, jawatan, tel) dalam blok `agen`.
Jangan masukkan komisen. Nilai tunai mesti tulis "tidak dijamin".

Data pelanggan sebenar dan folder `output/` tidak disimpan dalam git (lihat `.gitignore`) — hanya `data/contoh_asas360.json`.
