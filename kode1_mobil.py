"""
KODE 1 : PEMBUATAN MOBIL
"""

import math

import numpy as np

from dasar3d import (WARNA_BAN, WARNA_MOBIL, buat_balok, buat_silinder, buat_sisi,
                     rotasi_y, rotasi_z, translasi)


# ========== BAGIAN 1 : UKURAN DAN BATAS GERAK MOBIL ==========
PANJANG, LEBAR = 4.2, 1.6
JARI_RODA, TEBAL_RODA = 0.38, 0.24
JARAK_SUMBU = 2.6                               # jarak roda depan ke roda belakang
SETENGAH_PANJANG, SETENGAH_LEBAR = 2.3, 1.08    # ukuran kotak collision

KECEPATAN_MAKS, KECEPATAN_MUNDUR = 14, -4
BELOK_MAKS = math.radians(20)                   # batas belok roda depan
ARAH_MAKS = math.radians(35)                    # batas arah mobil

GRAVITASI = 9.8
RESTITUSI = 0.5             # 1 = pantulan sempurna, 0 = tidak memantul
LANTAI_Y = 0                # ketinggian permukaan jalan
TINGGI_JATUH = 0.8          # mobil dijatuhkan dari ketinggian ini saat start


# ========== BAGIAN 2 : BADAN BAWAH (BALOK) ==========
badan_bawah = buat_balok(PANJANG, 0.36, LEBAR, (0, 0.44, 0), WARNA_MOBIL)


# ========== BAGIAN 3 : BADAN ATAS / KAP DAN BAGASI (BALOK) ==========
badan_atas = buat_balok(PANJANG, 0.32, LEBAR, (0, 0.78, 0), WARNA_MOBIL, 0.94, 0.92)


# ========== BAGIAN 4 : KABIN (BALOK) ==========
# Sisi atasnya dikecilkan supaya bagian depan dan belakang kabin miring.
kabin = buat_balok(2.35, 0.56, 1.42, (-0.25, 1.22, 0), WARNA_MOBIL, 0.60, 0.84)


# ========== BAGIAN 5 : RODA (SILINDER) ==========
# arah = 1 untuk roda kanan, -1 untuk roda kiri.
def buat_roda(arah):
    roda = buat_silinder(JARI_RODA, TEBAL_RODA, (0, 0, 0), WARNA_BAN)

    # Lima jari-jari di sisi luar, supaya putaran roda terlihat
    z = arah * TEBAL_RODA / 2
    jari = np.array([(0.05, -0.03, z), (0.25, -0.05, z), (0.25, 0.05, z), (0.05, 0.03, z)])
    for i in range(5):
        titik = jari @ rotasi_z(2 * math.pi * i / 5)[:3, :3].T
        roda.append(buat_sisi(titik[::arah], WARNA_MOBIL))  # roda kiri: urutan dibalik
    return roda


# ========== BAGIAN 6 : SPATBOR / PENUTUP RODA (BALOK) ==========
# Posisinya dihitung dari tengah roda.
spatbor = buat_balok(1.02, 0.14, 0.30, (0, 0.48, 0), WARNA_MOBIL, 0.78, 0.85)


# ========== BAGIAN 7 : BUMPER (BALOK) DAN LAMPU (SILINDER) ==========
# arah = 1 untuk bagian depan, -1 untuk bagian belakang.
def buat_bumper_dan_lampu(arah):
    hasil = buat_balok(0.16, 0.14, 1.70, (arah * 2.18, 0.24, 0), WARNA_MOBIL)
    for z in (-0.58, 0.58):
        hasil += buat_silinder(0.12, 0.08, (arah * 2.14, 0.47, z), WARNA_MOBIL, "x")
    return hasil


class Mobil:
    # ========== BAGIAN 8 : MERAKIT MOBIL ==========
    def __init__(self, x_awal):
        self.x_awal = x_awal
        self.badan = badan_bawah + badan_atas
        self.ujung = {arah: buat_bumper_dan_lampu(arah) for arah in (1, -1)}
        self.roda = {arah: buat_roda(arah) for arah in (1, -1)}
        self.reset()

    def reset(self):
        """Mengembalikan mobil ke garis start."""
        self.x, self.y, self.z = self.x_awal, LANTAI_Y + TINGGI_JATUH, 0
        self.kecepatan_y = 0
        self.di_lantai = False      # True jika mobil sudah berhenti memantul
        self.arah = 0               # rotasi mobil, positif = ke kiri
        self.kecepatan = 0
        self.sudut_belok = 0        # belokan roda depan
        self.putaran_roda = 0

    # ========== BAGIAN 9 : GRAVITASI DAN PANTULAN DI LANTAI ==========
    def jatuh(self, dt):
        if self.di_lantai:
            return

        # Gravitasi mengubah kecepatan, lalu kecepatan mengubah posisi
        self.kecepatan_y -= GRAVITASI * dt
        self.y += self.kecepatan_y * dt

        # Collision dengan lantai: kecepatan dibalik dan dikurangi (v' = -e * v)
        if self.y <= LANTAI_Y:
            self.y = LANTAI_Y
            self.kecepatan_y = -RESTITUSI * self.kecepatan_y
            if self.kecepatan_y < 0.5:      # pantulan sudah kecil, mobil berhenti
                self.kecepatan_y = 0
                self.di_lantai = True

    # ========== BAGIAN 10 : GERAK MOBIL ==========
    # gas: 1 = maju, -1 = rem/mundur, 0 = dilepas | belok: 1 = kiri, -1 = kanan
    def gerak(self, gas, belok, dt):
        if not self.di_lantai:
            gas = 0         # mobil baru bisa jalan setelah berhenti memantul

        # Kecepatan: maju, rem/mundur, atau melambat karena gesekan
        percepatan = {1: 6, -1: -10, 0: -0.8 * self.kecepatan}[gas]
        self.kecepatan += percepatan * dt
        self.kecepatan = max(KECEPATAN_MUNDUR, min(self.kecepatan, KECEPATAN_MAKS))

        # Rotasi: makin besar belokan roda, makin cepat mobil berputar
        self.sudut_belok += (belok * BELOK_MAKS - self.sudut_belok) * min(8 * dt, 1)
        self.arah += self.kecepatan / JARAK_SUMBU * math.tan(self.sudut_belok) * dt
        self.arah = max(-ARAH_MAKS, min(self.arah, ARAH_MAKS))

        # Translasi: mobil bergerak sesuai arah hadapnya
        self.x += self.kecepatan * math.cos(self.arah) * dt
        self.z -= self.kecepatan * math.sin(self.arah) * dt

        # Roda berputar: sudut = jarak / jari-jari
        self.putaran_roda += self.kecepatan * dt / JARI_RODA

        # Mobil tidak bisa mundur melewati posisi start
        if self.x < self.x_awal:
            self.x, self.kecepatan = self.x_awal, max(self.kecepatan, 0)

    # ========== BAGIAN 11 : COLLISION DAN PANTULAN DI DINDING ==========
    def cek_tabrakan(self, batas_dinding):
        # Jarak dari tengah mobil ke sudut mobil yang paling luar (sumbu Z)
        jangkauan = (SETENGAH_PANJANG * abs(math.sin(self.arah))
                     + SETENGAH_LEBAR * math.cos(self.arah))
        if abs(self.z) + jangkauan <= batas_dinding:
            return      # mobil tidak menembus dinding

        # Kembalikan mobil ke dalam track (1 = dinding kanan, -1 = dinding kiri)
        sisi = 1 if self.z > 0 else -1
        self.z = sisi * (batas_dinding - jangkauan)

        # Pecah kecepatan menjadi sumbu X (searah jalan) dan Z (ke arah dinding)
        kecepatan_x = self.kecepatan * math.cos(self.arah)
        kecepatan_z = -self.kecepatan * math.sin(self.arah)

        # Pantulan hanya mengubah kecepatan yang mengarah ke dinding (v' = -e * v)
        if kecepatan_z * sisi > 0:
            kecepatan_z = -RESTITUSI * kecepatan_z
            self.arah = math.atan(-kecepatan_z / kecepatan_x)
            self.kecepatan = math.copysign(math.hypot(kecepatan_x, kecepatan_z),
                                           self.kecepatan)

    # ========== BAGIAN 12 : MENGGAMBAR MOBIL ==========
    # Painter's Algorithm: bagian yang jauh dari kamera digambar dulu.
    def gambar(self, kamera):
        matriks = translasi(self.x, self.y, self.z) @ rotasi_y(self.arah)

        # Posisi kamera dilihat dari mobil, untuk tahu sisi mana yang dekat
        kx, _, kz, _ = np.linalg.inv(matriks) @ [*kamera.posisi, 1]

        self.gambar_ujung(kamera, matriks, kx, dekat=False)
        self.gambar_roda(kamera, matriks, kx, kz, dekat=False)
        kamera.gambar(self.badan, matriks)
        self.gambar_roda(kamera, matriks, kx, kz, dekat=True)
        self.gambar_ujung(kamera, matriks, kx, dekat=True)
        kamera.gambar(kabin, matriks)

    def gambar_ujung(self, kamera, matriks, kx, dekat):
        """Menggambar bumper dan lampu."""
        for arah in (1, -1):
            if (kx * arah > PANJANG / 2) == dekat:
                kamera.gambar(self.ujung[arah], matriks)

    def gambar_roda(self, kamera, matriks, kx, kz, dekat):
        """Menggambar roda dan spatbor, mulai dari poros yang jauh."""
        depan, belakang = JARAK_SUMBU / 2, -JARAK_SUMBU / 2
        urutan = (depan, belakang) if kx < 0 else (belakang, depan)
        for arah in (1, -1):
            if (kz * arah > LEBAR / 2) != dekat:
                continue
            for x in urutan:
                # Translasi ke poros -> belok (rotasi Y) -> berputar (rotasi Z)
                poros = matriks @ translasi(x, JARI_RODA, arah * 0.95)
                belok = rotasi_y(self.sudut_belok if x == depan else 0)
                kamera.gambar(self.roda[arah], poros @ belok @ rotasi_z(-self.putaran_roda))
                kamera.gambar(spatbor, poros)
