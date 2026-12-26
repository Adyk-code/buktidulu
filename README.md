# BuktiDulu

Penjaga klaim riset berbahasa Indonesia: agent hanya boleh menerbitkan
klaim angka yang punya sitasi ke sumber dengan konteks yang cocok.
Bukti kosong atau tidak cocok berarti **abstain** ("belum
terverifikasi"), bukan mengarang.

> **Status: prototipe lokal, belum terhubung Future AGI.** Akun Future
> AGI sudah didaftarkan 26 Desember 2026 tetapi masih early-access
> waitlist: dashboard, API key, dan pembuatan project belum dapat
> diakses, dan credits signup $10 (ketentuan plan Developer gratis)
> belum terverifikasi masuk saldo. Kode ini tidak membuat panggilan
> jaringan. Lapisan `evaluate / guard / observe` masih implementasi
> lokal deterministik; adapter Future AGI (`FutureAGIEvalLayer`)
> sengaja belum diimplementasi dan akan error bila dipanggil, sampai
> akses platform keluar dari waitlist.

## Masalah yang diselesaikan

Klaim garapan/bounty sering mencampur angka: pool hadiah total dikutip
sebagai hadiah juara satu, reward kategori kritis dikutip untuk
kategori medium, atau angka karangan tanpa sumber sama sekali.
BuktiDulu memeriksa klaim terhadap potongan sumber dan memberi verdict:

- `supported` — semua angka klaim punya sitasi dengan konteks cocok;
  guard mengizinkan terbit.
- `contradicted` — sumber menyebut konteks yang sama dengan angka
  berbeda, atau angka dikutip untuk konteks yang salah; guard memblokir.
- `insufficient` — bukti tidak cukup; wajib abstain; guard memblokir.

## Cara jalan (offline, $0, Python 3.10+)

```bash
# Cek satu klaim
python3 -m buktidulu.cli \
  --claim 'Juara satu menerima hadiah $5.000.' \
  --source 'Pool hadiah total adalah $5.000. Juara satu menerima hadiah $250.'
# -> verdict contradicted, guard block (exit code 2)

# Jalankan eval dataset sintetis
python3 -m buktidulu.cli --eval data/eval_cases.jsonl

# Test
python3 -m unittest discover -s tests -v

# Demo web statis: buka demo/index.html di browser (tanpa server)
```

## Hasil eval (26 Desember 2026)

Dataset sintetis buatan sendiri, 40 kasus: 15 didukung, 10
bertentangan, 10 bukti kosong, 5 jebakan konteks (pool vs juara, dll).
Semua contoh sintetis, tanpa data pribadi.

| Metrik | Hasil |
|---|---|
| Akurasi verdict | 40/40 (1.000) |
| Akurasi abstain (bukti kosong) | 10/10 (1.000) |
| Guard leaks (klaim salah lolos) | 0 |
| Unit test | 13/13 lolos |

**Bacaan jujur:** angka ini dari dataset kecil buatan sendiri dan
aturan deterministik yang disetel terhadapnya — bukan bukti
generalisasi. Uji di luar dataset menunjukkan batasnya: parafrase
tanpa angka ("dua ratus lima puluh dolar") tidak dikenali dan berakhir
abstain (aman, tapi tidak membantu), dan klaim multi-angka yang
sebagian didukung tetap diblokir seluruhnya sampai semua angka
bersitasi. Langkah berikutnya yang masuk akal adalah dataset yang
lebih besar dan beragam, lalu membandingkan lapisan eval lokal ini
dengan evaluate/guard/observe Future AGI pada dataset yang sama.

## Struktur

- `buktidulu/core.py` — verifier deterministik klaim vs sumber
  (normalisasi angka format Indonesia: `5.000`, `1,75`).
- `buktidulu/eval_layer.py` — antarmuka abstrak evaluate/guard/observe,
  implementasi lokal, dan placeholder adapter Future AGI.
- `buktidulu/cli.py` — CLI cek klaim + runner eval.
- `data/eval_cases.jsonl` — 40 kasus sintetis (`data/make_dataset.py`
  generatornya).
- `demo/index.html` — demo statis offline untuk presentasi live.
- `tests/test_buktidulu.py` — 13 unit test.

## Batasan

- Pencocokan berbasis kata dan angka, bukan pemahaman semantik;
  parafrase jauh akan abstain.
- Hanya memeriksa klaim terhadap sumber yang diberikan; tidak menilai
  apakah sumbernya sendiri benar.
- Belum terhubung Future AGI (akun terdaftar, masih waitlist); belum
  ada submission hackathon.
