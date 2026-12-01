"""
KODE 2 : PEMBUATAN TRACK LURUS
"""

from dasar3d import (PUTIH, WARNA_DINDING, WARNA_JALAN, WARNA_LATAR, buat_balok,
                     buat_lantai)


# ========== SUB BAGIAN 1 : UKURAN TRACK ==========
X_MULAI, X_AKHIR = -16, 160     # ujung belakang dan ujung depan track
X_START, X_FINISH = 0, 80       # garis start dan garis finish
BATAS_DINDING = 5               # jarak dari tengah jalan ke dinding


# ========== SUB BAGIAN 2 : KOTAK JALAN ==========
jalan = [buat_lantai(X_MULAI, X_AKHIR, -BATAS_DINDING, BATAS_DINDING, WARNA_JALAN)]


# ========== SUB BAGIAN 3 : STRIP PUTIH DI TENGAH JALAN ==========
# Panjang setiap strip 2, lalu diberi jarak 2 ke strip berikutnya.
strip = [buat_lantai(x, x + 2, -0.1, 0.1, PUTIH)
         for x in range(X_START + 2, X_FINISH - 2, 4)]


# ========== SUB BAGIAN 4 : GARIS START ==========
garis_start = [buat_lantai(X_START, X_START + 0.5, -BATAS_DINDING, BATAS_DINDING, PUTIH)]


# ========== SUB BAGIAN 5 : GARIS FINISH ==========
# Dua baris kotak putih berselang-seling. Kotak hitamnya adalah warna jalan.
garis_finish = []
for baris in range(2):
    x = X_FINISH + baris
    for z in range(-BATAS_DINDING + baris, BATAS_DINDING, 2):
        garis_finish.append(buat_lantai(x, x + 1, z, z + 1, PUTIH))


# ========== SUB BAGIAN 6 : DINDING KANAN DAN KIRI (BALOK) ==========
# arah = 1 untuk dinding kanan, -1 untuk dinding kiri.
def buat_dinding(arah):
    posisi = ((X_MULAI + X_AKHIR) / 2, 0.3, arah * (BATAS_DINDING + 0.15))
    return buat_balok(X_AKHIR - X_MULAI, 0.6, 0.3, posisi, WARNA_DINDING)


dinding = {1: buat_dinding(1), -1: buat_dinding(-1)}


# ========== SUB BAGIAN 7 : MENGGAMBAR TRACK ==========
def gambar_jalan(kamera):
    kamera.layar.fill(WARNA_LATAR)      # latar polos satu warna
    kamera.gambar(jalan + strip + garis_start + garis_finish)


def gambar_dinding(kamera, di_depan_mobil):
    """Dinding menutupi mobil jika kamera berada di luar dinding itu."""
    for arah in (1, -1):
        if (kamera.posisi[2] * arah > BATAS_DINDING) == di_depan_mobil:
            kamera.gambar(dinding[arah])
