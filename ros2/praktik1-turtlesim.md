Berikut panduan lengkap setup dan menjalankan **`turtlesim`** di lingkungan `ros2-env` (Ubuntu 24.04 + ROS 2 Jazzy di atas CachyOS), termasuk fungsi tiap komponen dan perintahnya agar bisa langsung kamu masukkan ke catatan `.md`.

### Fungsi `turtlesim` & Komponen Utamanya

`turtlesim` adalah paket simulasi 2D ringan bawaan ROS 2 untuk mempelajari konsep dasar *node*, *topic*, *service*, dan koordinat tanpa membutuhkan robot fisik atau simulasi 3D berat:

* **`turtlesim_node`:** Menjalankan jendela simulasi 2D dengan seekor kura-kura (`turtle1`), menghitung posisi/orientasinya, dan mempublikasikan statusnya ke *topic* seperti `/turtle1/pose`.
* **`turtle_teleop_key`:** Membaca input tombol panah dari keyboard lalu mengirim perintah kecepatan linear dan sudut ke *topic* `/turtle1/cmd_vel`.
* **Perintah CLI `ros2` (`node`, `topic`, `service`):** Memantau daftar *node* aktif, mengintip isi data *topic* secara *real-time*, atau memanggil *service* bawaan seperti mengganti warna latar belakang atau mereset posisi kura-kura.

---

1. **Masuk ke container ros2-env, muat environment, lalu jalankan turtlesim_node:** Terminal 1 — Jendela simulasi.
   Buka terminal pertama dan jalankan:

```bash
distrobox enter ros2-env
bash
source /opt/ros/jazzy/setup.bash
```

*Fungsi:* Memasuki *container* Ubuntu 24.04, mengaktifkan *environment* ROS 2 Jazzy di sesi `bash`, dan menyalakan *node* simulasi `turtlesim_node`.
*Verification:* Muncul jendela grafis biru dengan seekor kura-kura di tengah serta log *node* berjalan di terminal. *(Jika jendela GUI tidak muncul atau bermasalah di sesi Wayland, jalankan `QT_QPA_PLATFORM=xcb ros2 run turtlesim turtlesim_node`.)*

2. **Buka terminal kedua dan jalankan turtle_teleop_key:** Terminal 2 — Kontrol keyboard.
   Buka tab atau jendela terminal baru, lalu jalankan:

```bash
distrobox enter ros2-env
bash
source /opt/ros/jazzy/setup.bash
ros2 run turtlesim turtle_teleop_key
```

*Fungsi:* Menjalankan *node* pengendali keyboard yang menerjemahkan tekanan tombol panah menjadi pesan kecepatan pada *topic* `/turtle1/cmd_vel`.
*Verification:* Klik area terminal kedua, tekan tombol panah atas/bawah/kiri/kanan, dan pastikan kura-kura pada jendela `turtlesim` bergerak serta meninggalkan jejak garis.

3. **Pantau node, topic, dan panggil service bawaan turtlesim:** Terminal 3 — Inspeksi & uji service.
   Buka terminal ketiga (sudah masuk `ros2-env`, `bash`, dan `source /opt/ros/jazzy/setup.bash`), lalu coba perintah berikut:

```bash
ros2 node list
ros2 topic list
ros2 topic echo /turtle1/pose --once
ros2 service call /clear std_srvs/srv/Empty
```

*Fungsi:*

* `ros2 node list` & `ros2 topic list`: Menampilkan daftar *node* dan jalur komunikasi *topic* yang sedang aktif.
* `ros2 topic echo /turtle1/pose --once`: Membaca satu kali data posisi `(x, y)` dan sudut (`theta`) kura-kura.
* `ros2 service call /clear std_srvs/srv/Empty`: Memanggil *service* `/clear` untuk menghapus jejak garis di layar simulasi.
  *Verification:* Perintah menampilkan `/turtlesim` dan `/teleop_turtle`, mencetak nilai koordinat `/turtle1/pose`, dan menghapus jejak garis pada jendela `turtlesim`.

---

### Cuplikan Markdown Siap Salin (`turtlesim.md`)

```markdown
# Praktik Dasar ROS 2 Jazzy dengan `turtlesim`

`turtlesim` adalah simulator 2D ringan bawaan ROS 2 untuk mempraktikkan komunikasi *node*, *topic*, dan *service* tanpa robot fisik.

## Fungsi Komponen Utama
- **`turtlesim_node`**: Menjalankan lingkungan simulasi 2D, menggerakkan kura-kura (`turtle1`), dan menerbitkan data posisi ke `/turtle1/pose`.
- **`turtle_teleop_key`**: Membaca input tombol panah keyboard dan mengirim perintah kecepatan gerak ke `/turtle1/cmd_vel`.
- **CLI `ros2` (`node`, `topic`, `service`)**: Memeriksa *node* aktif, memantau data *topic*, dan memicu *service* seperti `/clear` atau `/reset`.

## Langkah Setup & Menjalankan

### 1. Jalankan Simulasi (`Terminal 1`)
```bash
distrobox enter ros2-env
bash
source /opt/ros/jazzy/setup.bash
ros2 run turtlesim turtlesim_node
```

* **Fungsi**: Masuk ke container `ros2-env`, memuat environment ROS 2 Jazzy di `bash`, dan menjalankan *node* visualisasi/simulasi.
* **Catatan GUI Wayland**: Jika tampilan bermasalah, pakai `QT_QPA_PLATFORM=xcb ros2 run turtlesim turtlesim_node`.

### 2. Kendalikan Kura-Kura lewat Keyboard (`Terminal 2`)

```bash
distrobox enter ros2-env
bash
source /opt/ros/jazzy/setup.bash
ros2 run turtlesim turtle_teleop_key
```

* **Fungsi**: Mengirim perintah gerak (`cmd_vel`) saat tombol panah ditekan di jendela terminal ini.

### 3. Pantau Topic & Panggil Service (`Terminal 3`)

```bash
distrobox enter ros2-env
bash
source /opt/ros/jazzy/setup.bash
ros2 node list
ros2 topic list
ros2 topic echo /turtle1/pose --once
ros2 service call /clear std_srvs/srv/Empty
```

* **Fungsi**: Melihat *node* dan *topic* aktif, membaca posisi kura-kura, serta membersihkan jejak garis lewat *service* `/clear`.

```

<ElicitationsGroup message="Langkah praktik berikutnya setelah turtlesim berjalan:">
  <Elicitation label="Gerakkan turtlesim lewat perintah topic pub" query="Bagaimana cara menggerakkan turtlesim langsung dari terminal memakai ros2 topic pub?"/>
  <Elicitation label="Buat workspace & package Python pertama" query="Pandu aku membuat workspace colcon dan package Python pertama di ROS 2 Jazzy"/>
  <Elicitation label="Coba service spawn & set_pen" query="Bagaimana cara memunculkan kura-kura baru dan mengubah warna garis di turtlesim lewat service?"/>
</ElicitationsGroup>
```
