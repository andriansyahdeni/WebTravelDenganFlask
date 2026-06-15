-- phpMyAdmin SQL Dump
-- version 5.1.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Jun 15, 2026 at 07:04 AM
-- Server version: 10.4.21-MariaDB
-- PHP Version: 7.4.25

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `db_travelku`
--

-- --------------------------------------------------------

--
-- Table structure for table `admin`
--

CREATE TABLE `admin` (
  `id` int(11) NOT NULL,
  `nama` varchar(100) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `password` varchar(255) DEFAULT NULL,
  `role` varchar(50) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

--
-- Dumping data for table `admin`
--

INSERT INTO `admin` (`id`, `nama`, `email`, `password`, `role`) VALUES
(1, 'Administrator', 'admin@travelku.com', 'scrypt:32768:8:1$tOPdo8EskUNsVbIv$1e90a91a9a78fc371d1a134c74d6edfeb1538f309159835b280f1149ca3a0745eaee4a5abf534f5de51b922c530f3293618e29f7130dab4e6300ed6b31dd2400', 'superadmin');

-- --------------------------------------------------------

--
-- Table structure for table `galeri`
--

CREATE TABLE `galeri` (
  `id_galeri` int(11) NOT NULL,
  `id_paket` int(11) DEFAULT NULL,
  `judul` varchar(100) DEFAULT NULL,
  `deskripsi` text DEFAULT NULL,
  `gambar` varchar(255) DEFAULT NULL,
  `status` varchar(20) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------

--
-- Table structure for table `paket_wisata`
--

CREATE TABLE `paket_wisata` (
  `id_paket` int(11) NOT NULL,
  `nama_paket` varchar(255) DEFAULT NULL,
  `kota_tujuan` varchar(100) DEFAULT NULL,
  `kategori` varchar(100) DEFAULT NULL,
  `harga` int(11) DEFAULT NULL,
  `durasi_hari` int(11) DEFAULT NULL,
  `minat` text DEFAULT NULL,
  `deskripsi` text DEFAULT NULL,
  `gambar` varchar(255) DEFAULT NULL,
  `rating` float DEFAULT 4.5,
  `fasilitas` text DEFAULT NULL,
  `itinerary` text DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

--
-- Dumping data for table `paket_wisata`
--

INSERT INTO `paket_wisata` (`id_paket`, `nama_paket`, `kota_tujuan`, `kategori`, `harga`, `durasi_hari`, `minat`, `deskripsi`, `gambar`, `rating`, `fasilitas`, `itinerary`, `created_at`) VALUES
(1, 'Sunrise Bromo Adventure', 'Batu', 'Alam', 450000, 1, 'petualangan,fotografi', 'Wisata sunrise Bromo dan jeep adventure', 'batu 1.jpeg', 4.5, 'Transportasi, Guide, Jeep', '03:00|1: Penjemputan<br>05:00|1: Sunrise Bromo', '2026-06-14 12:02:07'),
(2, 'Healing Pantai Parangtritis', 'Jogja', 'Pantai', 300000, 1, 'healing,romantis', 'Menikmati pantai dan sunset Jogja', 'jogja 1.jpeg', 4.5, 'Transportasi, Makan', '08:00|1: Penjemputan<br>16:00|1: Sunset', '2026-06-14 12:02:07'),
(3, 'Family Trip Jatim Park', 'Batu', 'Hiburan', 550000, 2, 'keluarga,anak', 'Paket wisata keluarga ke Jatim Park', 'batu 2.jpeg', 4.5, 'Hotel, Tiket Masuk, Makan', '09:00|1: Masuk Jatim Park<br>19:00|2: Kembali', '2026-06-14 12:02:07'),
(4, 'Eksplor Malioboro Heritage', 'Jogja', 'Budaya', 250000, 1, 'sejarah,kuliner', 'Wisata budaya dan kuliner Malioboro', 'jogja 2.jpeg', 4.5, 'Guide, Makan Malam', '10:00|1: Keliling Malioboro', '2026-06-14 12:02:07'),
(5, 'Bali Romantic Escape', 'Bali', 'Pantai', 1200000, 3, 'romantis,healing', 'Paket honeymoon dan sunset Bali', 'bali 1.jpeg', 4.5, 'Hotel Bintang 4, Dinner, Transport', '14:00|1: Check-in Hotel<br>18:00|2: Dinner', '2026-06-14 12:02:07'),
(6, 'Bandung Culinary Tour', 'Bandung', 'Kuliner', 400000, 1, 'kuliner,healing', 'Wisata kuliner khas Bandung', 'bandung 1.jpeg', 4.5, 'Transport, Guide', '09:00|1: Kuliner Pagi', '2026-06-14 12:02:07'),
(7, 'Lembang Nature Camp', 'Bandung', 'Alam', 650000, 2, 'camping,petualangan', 'Camping dan outbound di Lembang', 'bandung 2.jpeg', 4.5, 'Tenda, Makan, Api Unggun', '15:00|1: Check-in Camp', '2026-06-14 12:02:07'),
(8, 'Ubud Culture Journey', 'Bali', 'Budaya', 950000, 2, 'budaya,healing', 'Menjelajahi budaya dan seni Ubud', 'bali 2.jpeg', 4.5, 'Guide, Tiket', '09:00|1: Visit Museum', '2026-06-14 12:02:07'),
(9, 'Batu Night Spectacular Trip', 'Batu', 'Hiburan', 350000, 1, 'hiburan,fotografi', 'Wisata malam dan taman lampu', 'batu 3.jpeg', 4.5, 'Tiket Masuk', '18:00|1: Masuk Wahana', '2026-06-14 12:02:07'),
(10, 'Jogja Edu Heritage', 'Jogja', 'Edukasi', 500000, 2, 'edukasi,sejarah', 'Wisata museum dan candi bersejarah', 'jogja 3.jpeg', 4.5, 'Transport, Tiket, Makan', '08:00|1: Candi Borobudur', '2026-06-14 12:02:07'),
(11, 'Bali Hidden Beach Tour', 'Bali', 'Pantai', 800000, 2, 'healing,fotografi', 'Menjelajahi pantai tersembunyi Bali', 'bali 3.jpeg', 4.5, 'Transport, Guide', '07:00|1: Explore Pantai', '2026-06-14 12:02:07'),
(12, 'Bandung Instagramable Spot', 'Bandung', 'Hiburan', 450000, 1, 'fotografi,healing', 'Wisata spot foto populer Bandung', 'bandung 3.jpeg', 4.5, 'Tiket, Transport', '09:00|1: Spot Foto', '2026-06-14 12:02:07'),
(13, 'Jeep Lava Tour Merapi', 'Jogja', 'Petualangan', 600000, 1, 'petualangan,fotografi', 'Tour jeep area Gunung Merapi', 'jogja 4.jpeg', 4.5, 'Jeep, Guide', '07:00|1: Lava Tour', '2026-06-14 12:02:07'),
(14, 'Bali Family Fun Trip', 'Bali', 'Hiburan', 1300000, 3, 'keluarga,anak', 'Wisata keluarga dan waterpark Bali', 'bali 4.jpeg', 4.5, 'Hotel, Tiket, Transport', '09:00|1: Waterpark', '2026-06-14 12:02:07'),
(15, 'Floating Market Bandung', 'Bandung', 'Kuliner', 300000, 1, 'kuliner,keluarga', 'Wisata kuliner dan belanja', 'bandung 4.jpeg', 4.5, 'Tiket', '10:00|1: Floating Market', '2026-06-14 12:02:07'),
(16, 'Coban Rondo Nature Escape', 'Batu', 'Alam', 400000, 1, 'petualangan,healing', 'Wisata alam air terjun', 'batu 4.jpeg', 4.5, 'Tiket, Makan', '09:00|1: Air Terjun', '2026-06-14 12:02:07'),
(17, 'Bali Sunset Dinner', 'Bali', 'Pantai', 1000000, 1, 'romantis,kuliner', 'Makan malam romantis di pantai', 'bali.jpeg', 4.5, 'Dinner, Transport', '18:00|1: Sunset Dinner', '2026-06-14 12:02:07'),
(18, 'Bandung City Sight', 'Bandung', 'Hiburan', 250000, 1, 'keluarga,hiburan', 'Keliling kota Bandung', 'bandung.jpeg', 4.5, 'Transport', '09:00|1: City Tour', '2026-06-14 12:02:07'),
(19, 'Batu Apple Picking', 'Batu', 'Alam', 350000, 1, 'keluarga,kuliner', 'Petik apel segar di kebun', 'batu.jpeg', 4.5, 'Tiket, Makan', '09:00|1: Kebun Apel', '2026-06-14 12:02:07'),
(20, 'Jogja Kraton Tour', 'Jogja', 'Budaya', 200000, 1, 'sejarah,budaya', 'Wisata budaya Keraton Jogja', 'jogja.jpeg', 4.5, 'Guide', '09:00|1: Keraton', '2026-06-14 12:02:07'),
(21, 'Paket New', 'Bali', 'Budaya & Sejarah', 50000, 1, 'minat_edukasi,minat_sejarah,minat_outdoor', 'asas', 'image2.jpg', 4.5, 'Guide, Tiket Wisata, Bantal, Selimut', '07:00-09:00~1~Penjemputan||22:18-23:20~1~Pulang', '2026-06-14 12:48:37');

-- --------------------------------------------------------

--
-- Table structure for table `pelanggan`
--

CREATE TABLE `pelanggan` (
  `id_pelanggan` int(11) NOT NULL,
  `nama` varchar(100) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `telepon` varchar(20) DEFAULT NULL,
  `alamat` text DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

--
-- Dumping data for table `pelanggan`
--

INSERT INTO `pelanggan` (`id_pelanggan`, `nama`, `email`, `telepon`, `alamat`, `created_at`) VALUES
(1, 'Deni Andriansyah', 'andriansyahdeni2004@gmail.com', '085604667864', 'asas', '2026-06-14 12:47:00');

-- --------------------------------------------------------

--
-- Table structure for table `pesanan`
--

CREATE TABLE `pesanan` (
  `id_pesanan` int(11) NOT NULL,
  `id_pelanggan` int(11) DEFAULT NULL,
  `id_paket` int(11) DEFAULT NULL,
  `tgl_pesan` date DEFAULT NULL,
  `tgl_berangkat` date DEFAULT NULL,
  `jumlah_orang` int(11) DEFAULT NULL,
  `total_harga` int(11) DEFAULT NULL,
  `status` varchar(50) DEFAULT NULL,
  `catatan` text DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

--
-- Dumping data for table `pesanan`
--

INSERT INTO `pesanan` (`id_pesanan`, `id_pelanggan`, `id_paket`, `tgl_pesan`, `tgl_berangkat`, `jumlah_orang`, `total_harga`, `status`, `catatan`, `created_at`) VALUES
(1, 1, 11, '2026-06-14', '2026-06-14', 1, 800000, 'paid', 'asa', '2026-06-14 12:47:00');

-- --------------------------------------------------------

--
-- Table structure for table `profil_perusahaan`
--

CREATE TABLE `profil_perusahaan` (
  `id` int(11) NOT NULL,
  `nama` varchar(100) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `telepon` varchar(20) DEFAULT NULL,
  `alamat` text DEFAULT NULL,
  `deskripsi` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

--
-- Dumping data for table `profil_perusahaan`
--

INSERT INTO `profil_perusahaan` (`id`, `nama`, `email`, `telepon`, `alamat`, `deskripsi`) VALUES
(1, 'TravelKu Indonesia', 'info@travelku.id', '0812-3456-7890', 'Jl. Wisata No. 123, Jakarta, Indonesia', 'TravelKu adalah mitra perjalanan terpercaya Anda yang menyediakan paket wisata pilihan dengan layanan terbaik. Kami berkomitmen untuk memberikan pengalaman liburan yang tak terlupakan dengan harga yang kompetitif dan destinasi yang dikurasi secara profesional.');

-- --------------------------------------------------------

--
-- Table structure for table `review`
--

CREATE TABLE `review` (
  `id_review` int(11) NOT NULL,
  `id_paket` int(11) DEFAULT NULL,
  `id_pelanggan` int(11) DEFAULT NULL,
  `rating` int(11) DEFAULT NULL,
  `komentar` text DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------

--
-- Table structure for table `transaksi`
--

CREATE TABLE `transaksi` (
  `id_transaksi` int(11) NOT NULL,
  `id_pesanan` int(11) DEFAULT NULL,
  `jenis` varchar(20) DEFAULT NULL,
  `jumlah` int(11) DEFAULT NULL,
  `keterangan` text DEFAULT NULL,
  `tgl_transaksi` date DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

--
-- Indexes for dumped tables
--

--
-- Indexes for table `admin`
--
ALTER TABLE `admin`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `galeri`
--
ALTER TABLE `galeri`
  ADD PRIMARY KEY (`id_galeri`);

--
-- Indexes for table `paket_wisata`
--
ALTER TABLE `paket_wisata`
  ADD PRIMARY KEY (`id_paket`);

--
-- Indexes for table `pelanggan`
--
ALTER TABLE `pelanggan`
  ADD PRIMARY KEY (`id_pelanggan`);

--
-- Indexes for table `pesanan`
--
ALTER TABLE `pesanan`
  ADD PRIMARY KEY (`id_pesanan`);

--
-- Indexes for table `profil_perusahaan`
--
ALTER TABLE `profil_perusahaan`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `review`
--
ALTER TABLE `review`
  ADD PRIMARY KEY (`id_review`);

--
-- Indexes for table `transaksi`
--
ALTER TABLE `transaksi`
  ADD PRIMARY KEY (`id_transaksi`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `admin`
--
ALTER TABLE `admin`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT for table `galeri`
--
ALTER TABLE `galeri`
  MODIFY `id_galeri` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `paket_wisata`
--
ALTER TABLE `paket_wisata`
  MODIFY `id_paket` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=22;

--
-- AUTO_INCREMENT for table `pelanggan`
--
ALTER TABLE `pelanggan`
  MODIFY `id_pelanggan` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `pesanan`
--
ALTER TABLE `pesanan`
  MODIFY `id_pesanan` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `profil_perusahaan`
--
ALTER TABLE `profil_perusahaan`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `review`
--
ALTER TABLE `review`
  MODIFY `id_review` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `transaksi`
--
ALTER TABLE `transaksi`
  MODIFY `id_transaksi` int(11) NOT NULL AUTO_INCREMENT;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
