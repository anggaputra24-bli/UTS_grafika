"""
UTS GRAFIKA KOMPUTER - ANIMASI MOBIL 3D (Python, Pygame, NumPy)

Panah atas/bawah : gas / rem dan mundur     Panah kiri/kanan : belok
M : mode otomatis    C : ganti kamera    R : ulang    Esc : keluar
"""

import math

import pygame

from dasar3d import PUTIH, WARNA_DINDING, WARNA_JALAN, WARNA_MOBIL, Kamera
from kode1_mobil import SETENGAH_PANJANG, Mobil
from kode2_track import BATAS_DINDING, X_FINISH, X_START, gambar_dinding, gambar_jalan


# ========== BAGIAN 1 : PENGATURAN ==========
LEBAR, TINGGI = 1000, 650
SKALA = 1.5             # gambar dibuat lebih besar lalu dikecilkan agar halus
JEDA_FINISH = 1.2       # lama tulisan FINISH sebelum kembali ke start (detik)
X_AWAL = X_START - SETENGAH_PANJANG - 0.7

# Nama kamera, posisi kamera dari mobil, dan titik yang dilihat dari mobil
DAFTAR_KAMERA = [
    ("Serong", (-7.0, 3.2, 3.8), (1.5, 1.2, -0.5)),
    ("Belakang", (-8.5, 3.4, 0.0), (4.0, 1.4, 0.0)),
    ("Samping", (0.5, 3.0, 10.5), (0.5, 1.3, 0.0)),
    ("Depan", (8.0, 3.0, 3.8), (-1.0, 1.1, 0.0)),
]


# ========== BAGIAN 2 : KENDALI MOBIL ==========
def baca_tombol():
    tombol = pygame.key.get_pressed()
    gas = int(tombol[pygame.K_UP]) - int(tombol[pygame.K_DOWN])
    belok = int(tombol[pygame.K_LEFT]) - int(tombol[pygame.K_RIGHT])
    return gas, belok


def kendali_otomatis(mobil):
    """Mobil maju sendiri sambil sedikit berkelok."""
    z_tujuan = 1.2 * math.sin(mobil.x * 0.15)
    belok = (mobil.z - z_tujuan) * 0.5 - mobil.arah * 2
    return 1, max(-1, min(belok, 1))


# ========== BAGIAN 3 : MENGGAMBAR ADEGAN 3D ==========
def gambar_adegan(kamera, mobil, nomor_kamera):
    # Kamera mengikuti mobil
    _, posisi, target = DAFTAR_KAMERA[nomor_kamera]
    x, z = mobil.x, mobil.z * 0.5
    kamera.atur((x + posisi[0], posisi[1], z + posisi[2]),
                (x + target[0], target[1], z + target[2]))

    # Urutan gambar dari yang paling jauh
    gambar_jalan(kamera)
    gambar_dinding(kamera, di_depan_mobil=False)
    mobil.gambar(kamera)
    gambar_dinding(kamera, di_depan_mobil=True)


# ========== BAGIAN 4 : TULISAN DI LAYAR ==========
def gambar_kotak(layar, font, kotak, *daftar_teks):
    """Menggambar kotak gelap beserta tulisannya: (teks, posisi)."""
    pygame.draw.rect(layar, WARNA_JALAN, kotak, border_radius=10)
    for teks, posisi in daftar_teks:
        layar.blit(font.render(teks, True, PUTIH), posisi)


def gambar_info(layar, font, mobil, info_lain):
    # Kotak info di kiri atas
    info = [
        "MOBIL 3D - UTS GRAFIKA",
        f"Kecepatan    : {mobil.kecepatan * 3.6:.0f} km/jam",
        f"Posisi x,y,z : {mobil.x:.1f}, {mobil.y:.1f}, {mobil.z:.1f}",
        f"Rotasi mobil : {math.degrees(mobil.arah):.0f} derajat",
        f"Putaran roda : {math.degrees(mobil.putaran_roda) % 360:.0f} derajat",
    ] + info_lain
    gambar_kotak(layar, font, (15, 15, 270, 221),
                 *[(teks, (30, 25 + i * 20)) for i, teks in enumerate(info)])

    # Petunjuk tombol di kiri bawah
    petunjuk = "Panah: jalan | M: otomatis | C: kamera | R: ulang | Esc: keluar"
    gambar_kotak(layar, font, (15, 605, 560, 30), (petunjuk, (27, 611)))

    # Garis progres dari start ke finish di kanan atas
    progres = (mobil.x - X_AWAL) / (X_FINISH - SETENGAH_PANJANG - X_AWAL)
    panjang = int(310 * max(0, min(progres, 1)))
    gambar_kotak(layar, font, (600, 15, 360, 56), ("START", (620, 49)), ("FINISH", (882, 49)))
    pygame.draw.rect(layar, WARNA_DINDING, (620, 34, 310, 8), border_radius=4)
    pygame.draw.rect(layar, PUTIH, (620, 34, panjang, 8), border_radius=4)
    pygame.draw.circle(layar, WARNA_MOBIL, (620 + panjang, 38), 9)


# ========== BAGIAN 5 : PROGRAM UTAMA ==========
def main():
    pygame.init()
    layar = pygame.display.set_mode((LEBAR, TINGGI))
    pygame.display.set_caption("UTS Grafika Komputer - Mobil 3D")
    jam = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 15)
    font_besar = pygame.font.SysFont("consolas", 46, bold=True)

    layar_besar = pygame.Surface((int(LEBAR * SKALA), int(TINGGI * SKALA)))
    kamera = Kamera(layar_besar)
    mobil = Mobil(X_AWAL)
    nomor_kamera, otomatis = 0, True
    jumlah_finish, waktu, terbaik = 0, 0, None
    sisa_finish = 0         # lebih dari 0 berarti mobil baru saja finish

    berjalan = True
    while berjalan:
        dt = min(jam.tick(60) / 1000, 0.05)

        # --- Membaca input ---
        for event in pygame.event.get():
            tombol = event.key if event.type == pygame.KEYDOWN else None
            if event.type == pygame.QUIT or tombol == pygame.K_ESCAPE:
                berjalan = False
            elif tombol == pygame.K_m:
                otomatis = not otomatis
            elif tombol == pygame.K_c:
                nomor_kamera = (nomor_kamera + 1) % len(DAFTAR_KAMERA)
            elif tombol == pygame.K_r:
                mobil.reset()
                waktu = sisa_finish = 0

        gas, belok = baca_tombol()
        if gas or belok:
            otomatis = False        # tombol panah mengambil alih kendali
        if otomatis:
            gas, belok = kendali_otomatis(mobil)
        if sisa_finish > 0:
            gas, belok = 0, 0       # setelah finish, mobil hanya meluncur

        # --- Gravitasi, gerak mobil, dan collision dengan dinding ---
        mobil.jatuh(dt)
        mobil.gerak(gas, belok, dt)
        mobil.cek_tabrakan(BATAS_DINDING)

        # --- Mengecek finish, lalu mobil kembali ke garis start ---
        if sisa_finish > 0:
            sisa_finish -= dt
            if sisa_finish <= 0:
                mobil.reset()
                waktu = 0
        elif mobil.x > X_AWAL:
            waktu += dt
            if mobil.x + SETENGAH_PANJANG >= X_FINISH:
                jumlah_finish += 1
                terbaik = min(waktu, terbaik or waktu)
                sisa_finish = JEDA_FINISH

        # --- Menggambar adegan 3D dan tulisan ---
        gambar_adegan(kamera, mobil, nomor_kamera)
        pygame.transform.smoothscale(layar_besar, (LEBAR, TINGGI), layar)
        gambar_info(layar, font, mobil, [
            f"Finish       : {jumlah_finish} kali",
            f"Waktu        : {waktu:.1f} detik",
            f"Terbaik      : {terbaik:.1f} detik" if terbaik else "Terbaik      : -",
            f"Mode         : {'Otomatis' if otomatis else 'Manual'}",
            f"Kamera       : {DAFTAR_KAMERA[nomor_kamera][0]}",
        ])
        if sisa_finish > 0:
            gambar_kotak(layar, font_besar, (388, 137, 225, 66), ("FINISH!", (413, 147)))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
