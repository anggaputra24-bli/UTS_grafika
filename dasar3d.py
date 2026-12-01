"""
DASAR 3D : warna, matriks transformasi, bentuk dasar, pencahayaan, dan kamera
Sumbu yang dipakai:  X = depan,  Y = atas,  Z = kanan
"""

import math

import numpy as np
import pygame


# ========== BAGIAN 1 : WARNA ==========
WARNA_MOBIL = (245, 245, 245)
WARNA_BAN = (12, 12, 12)
WARNA_JALAN = (38, 38, 38)
WARNA_DINDING = (105, 105, 105)
WARNA_LATAR = (178, 212, 232)
PUTIH = (255, 255, 255)


# ========== BAGIAN 2 : MATRIKS TRANSFORMASI 4x4 ==========
def translasi(x, y, z):
    return np.array([[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, z], [0, 0, 0, 1]])


def rotasi_y(sudut):
    c, s = math.cos(sudut), math.sin(sudut)
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]])


def rotasi_z(sudut):
    c, s = math.cos(sudut), math.sin(sudut)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])


# ========== BAGIAN 3 : BENTUK DASAR ==========
# Objek 3D = daftar sisi. Satu sisi berisi titik, normal (arah hadap), dan warna.
# Titik ditulis berlawanan arah jarum jam jika dilihat dari luar.
def buat_sisi(titik, warna):
    titik = np.array(titik, dtype=float)

    # Normal permukaan = cross product, lalu dinormalisasi agar panjangnya 1
    a, b, c = titik[:3]
    normal = np.cross(b - a, c - a)
    normal = normal / np.linalg.norm(normal)

    # Koordinat homogen: (x, y, z) menjadi (x, y, z, 1)
    homogen = np.column_stack([titik, np.ones(len(titik))])
    return homogen, normal, warna


def buat_balok(panjang, tinggi, lebar, posisi, warna, atas_x=1, atas_z=1):
    """posisi = titik tengah. atas_x dan atas_z mengecilkan sisi atas balok."""
    px, py, pz = posisi
    titik = []
    for y, skala_x, skala_z in ((-tinggi / 2, 1, 1), (tinggi / 2, atas_x, atas_z)):
        x, z = panjang / 2 * skala_x, lebar / 2 * skala_z
        titik += [(px - x, py + y, pz - z), (px + x, py + y, pz - z),
                  (px + x, py + y, pz + z), (px - x, py + y, pz + z)]

    # Urutan sisi: kanan, kiri, depan, belakang, atas, bawah
    nomor_titik = [(3, 2, 6, 7), (1, 0, 4, 5), (2, 1, 5, 6),
                   (0, 3, 7, 4), (7, 6, 5, 4), (0, 1, 2, 3)]
    return [buat_sisi([titik[i] for i in nomor], warna) for nomor in nomor_titik]


def buat_silinder(jari, tebal, posisi, warna, arah="z", jumlah=20):
    """Silinder searah sumbu z (untuk roda) atau sumbu x (untuk lampu)."""
    putar = rotasi_y(math.pi / 2 if arah == "x" else 0)[:3, :3]

    def lingkaran(z):
        sudut = [2 * math.pi * i / jumlah for i in range(jumlah)]
        titik = np.array([(jari * math.cos(a), jari * math.sin(a), z) for a in sudut])
        return titik @ putar.T + posisi

    pangkal, ujung = lingkaran(-tebal / 2), lingkaran(tebal / 2)
    selimut = [buat_sisi([pangkal[i - 1], pangkal[i], ujung[i], ujung[i - 1]], warna)
               for i in range(jumlah)]
    return selimut + [buat_sisi(ujung, warna), buat_sisi(pangkal[::-1], warna)]


def buat_lantai(x1, x2, z1, z2, warna):
    """Kotak datar di lantai (y = 0)."""
    return buat_sisi([(x1, 0, z2), (x2, 0, z2), (x2, 0, z1), (x1, 0, z1)], warna)


# ========== BAGIAN 4 : PENCAHAYAAN (LAMBERT) DAN FLAT SHADING ==========
ARAH_CAHAYA = np.array([-0.3, 0.8, 0.5]) / np.linalg.norm([-0.3, 0.8, 0.5])
AMBIENT = 0.65      # cahaya dasar yang mengenai semua sisi
DIFFUSE = 0.40      # cahaya tambahan untuk sisi yang menghadap sumber cahaya


def hitung_warna(warna_material, normal):
    """Rumus Lambert: I = ambient + diffuse * max(0, normal . arah cahaya)"""
    intensitas = max(0, np.dot(normal, ARAH_CAHAYA))
    kecerahan = AMBIENT + DIFFUSE * intensitas
    return [min(int(w * kecerahan), 255) for w in warna_material]


# ========== BAGIAN 5 : KAMERA DAN CARA MENGGAMBAR ==========
BATAS_DEKAT = 0.5


class Kamera:
    def __init__(self, layar):
        self.layar = layar
        self.lebar, self.tinggi = layar.get_size()
        self.fokus = self.tinggi * 1.05

    def atur(self, posisi, target):
        """Menentukan posisi kamera dan titik yang dilihat."""
        self.posisi = np.array(posisi)
        depan = np.array(target) - self.posisi
        kanan = np.cross(depan, [0, 1, 0])
        atas = np.cross(kanan, depan)
        self.arah = np.array([v / np.linalg.norm(v) for v in (kanan, atas, depan)])

    def potong_dekat(self, titik):
        """Membuang bagian sisi yang berada di belakang kamera."""
        hasil = []
        for i in range(len(titik)):
            a, b = titik[i - 1], titik[i]
            if (a[2] > BATAS_DEKAT) != (b[2] > BATAS_DEKAT):
                hasil.append(a + (b - a) * (BATAS_DEKAT - a[2]) / (b[2] - a[2]))
            if b[2] > BATAS_DEKAT:
                hasil.append(b)
        return hasil

    def proyeksi(self, titik):
        """Proyeksi perspektif: titik 3D menjadi titik 2D di layar."""
        x, y, z = titik
        return (self.lebar / 2 + self.fokus * x / z,
                self.tinggi / 2 - self.fokus * y / z)

    def gambar(self, objek, matriks=np.eye(4)):
        for homogen, normal, warna in objek:
            # 1. Transformasi ke koordinat dunia (normal hanya ikut dirotasi)
            titik = (matriks @ homogen.T).T[:, :3]
            normal = matriks[:3, :3] @ normal

            # 2. Back-face culling: sisi yang membelakangi kamera dilewati
            tengah = titik.mean(axis=0)
            if np.dot(normal, self.posisi - tengah) <= 0:
                continue

            # 3. Ubah ke koordinat kamera, lalu proyeksikan ke layar
            titik = self.potong_dekat((titik - self.posisi) @ self.arah.T)
            polygon = [self.proyeksi(t) for t in titik]

            # 4. Flat shading: satu sisi digambar dengan satu warna
            if len(polygon) >= 3:
                pygame.draw.polygon(self.layar, hitung_warna(warna, normal), polygon)
