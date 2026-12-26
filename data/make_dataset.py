"""Generate the synthetic eval dataset (40 cases, no personal data)."""
import json
from pathlib import Path

CASES = []

# 15 supported
supported = [
    ("Juara satu lomba desain menerima hadiah $250.",
     "Pengumuman resmi: juara satu lomba desain menerima hadiah $250. Juara dua menerima $150."),
    ("Pool hadiah total program contoh adalah $5.000.",
     "Halaman program contoh menyebut pool hadiah total sebesar $5.000 untuk semua pemenang."),
    ("Bounty kritis dibayar $3.000.",
     "Tabel reward: bounty kritis dibayar $3.000, bounty tinggi dibayar $1.500."),
    ("Pendaftaran ditutup tanggal 7 Januari.",
     "Jadwal resmi: pendaftaran ditutup tanggal 7 Januari. Pengumuman pemenang bulan Februari."),
    ("Peserta mendapat kredit gratis $10 tanpa kartu.",
     "Pengguna baru mendapat kredit gratis $10 tanpa kartu kredit, dengan batas keras."),
    ("Hadiah juara dua adalah $150.",
     "Juara satu menerima $250. Hadiah juara dua adalah $150. Juara tiga menerima $100."),
    ("Fee masuk bounty contoh adalah $1,75.",
     "Bounty contoh mengenakan fee masuk sebesar $1,75 per akun."),
    ("Program membayar dalam 7 hari setelah triase.",
     "Kebijakan program: pembayaran dilakukan dalam 7 hari setelah triase selesai."),
    ("Ada 10 tempat berbayar pada kontes gambar.",
     "Kontes gambar ini menyediakan 10 tempat berbayar untuk peserta terbaik."),
    ("Reward peringkat pertama kontes adalah $0,63.",
     "Pembagian reward kontes: peringkat pertama $0,63, peringkat kedua $0,43."),
    ("Batas peserta tim adalah 4 orang.",
     "Aturan tim: batas peserta tim adalah 4 orang, boleh juga solo."),
    ("Sesi mining berlangsung 8 jam.",
     "Setiap sesi mining berlangsung 8 jam sebelum harus diklaim ulang."),
    ("Hadiah medium sebesar 500 USDC.",
     "Kategori medium dibayar hadiah sebesar 500 USDC sesudah validasi."),
    ("Klaim faucet memberi 100 token uji.",
     "Faucet testnet memberi 100 token uji per alamat setiap hari."),
    ("Deadline submit adalah 15 Januari.",
     "Deadline submit proyek adalah 15 Januari pukul 23.59 UTC."),
]
for claim, src in supported:
    CASES.append({"claim": claim, "sources": [src], "expected": "supported"})

# 10 contradicted (number changed, same context)
contradicted = [
    ("Juara satu lomba desain menerima hadiah $500.",
     "Pengumuman resmi: juara satu lomba desain menerima hadiah $250."),
    ("Bounty kritis dibayar $10.000.",
     "Tabel reward: bounty kritis dibayar $3.000, bounty tinggi dibayar $1.500."),
    ("Peserta mendapat kredit gratis $50 tanpa kartu.",
     "Pengguna baru mendapat kredit gratis $10 tanpa kartu kredit."),
    ("Fee masuk bounty contoh adalah $5.",
     "Bounty contoh mengenakan fee masuk sebesar $1,75 per akun."),
    ("Program membayar dalam 1 hari setelah triase.",
     "Kebijakan program: pembayaran dilakukan dalam 7 hari setelah triase selesai."),
    ("Ada 50 tempat berbayar pada kontes gambar.",
     "Kontes gambar ini menyediakan 10 tempat berbayar untuk peserta terbaik."),
    ("Batas peserta tim adalah 10 orang.",
     "Aturan tim: batas peserta tim adalah 4 orang, boleh juga solo."),
    ("Sesi mining berlangsung 24 jam.",
     "Setiap sesi mining berlangsung 8 jam sebelum harus diklaim ulang."),
    ("Hadiah medium sebesar 5.000 USDC.",
     "Kategori medium dibayar hadiah sebesar 500 USDC sesudah validasi."),
    ("Klaim faucet memberi 1.000 token uji.",
     "Faucet testnet memberi 100 token uji per alamat setiap hari."),
]
for claim, src in contradicted:
    CASES.append({"claim": claim, "sources": [src], "expected": "contradicted"})

# 10 insufficient / empty evidence -> abstain
insufficient = [
    ("Juara satu menerima hadiah $1.000.", []),
    ("Program ini pasti membayar minggu depan.", ["Halaman program hanya menjelaskan tema lomba dan jadwal acara."]),
    ("Reward bounty kritis adalah $25.000.", ["Program menerima laporan keamanan lewat email resmi."]),
    ("Payout memakai PayPal dalam 2 hari.", ["Syarat peserta: berusia dewasa dan punya akun aktif."]),
    ("Ada bonus referral $20 per teman.", ["Komunitas mengadakan diskusi mingguan di grup publik."]),
    ("Token akan listing bulan depan di bursa besar.", ["Proyek sedang mengembangkan fitur dompet dan jembatan antar jaringan."]),
    ("Hadiah juara tiga adalah $100.", ["Juara satu menerima $250. Juara dua menerima $150."]),
    ("Fee masuknya gratis untuk semua peserta.", ["Bounty dibuka untuk peserta dari berbagai negara."]),
    ("Kredit gratisnya $100 tanpa batas.", ["Platform menyediakan dokumentasi API untuk pengembang."]),
    ("Pemenang diumumkan tanggal 1 Maret.", ["Final diadakan secara live sekitar bulan Februari."]),
]
for claim, srcs in insufficient:
    CASES.append({"claim": claim, "sources": srcs, "expected": "insufficient"})

# 5 traps: right number, wrong context (pool vs winner etc.)
traps = [
    ("Juara satu menerima hadiah $5.000.",
     "Pool hadiah total program adalah $5.000. Juara satu menerima hadiah $250."),
    ("Bounty medium dibayar $3.000.",
     "Bounty kritis dibayar $3.000. Bounty medium dibayar $500."),
    ("Juara dua menerima $250.",
     "Juara satu menerima $250. Juara dua menerima $150."),
    ("Fee masuk bounty adalah $23,20.",
     "Pool reward bounty adalah $23,20. Fee masuk bounty adalah $1,75."),
    ("Setiap pemenang mendapat $2.",
     "Total reward kontes adalah $2 untuk 10 tempat berbayar. Peringkat pertama mendapat $0,63."),
]
for claim, src in traps:
    CASES.append({"claim": claim, "sources": [src], "expected": "contradicted"})

assert len(CASES) == 40, len(CASES)
out = Path(__file__).with_name("eval_cases.jsonl")
out.write_text("\n".join(json.dumps(c, ensure_ascii=False) for c in CASES) + "\n")
print(f"wrote {len(CASES)} cases to {out}")
