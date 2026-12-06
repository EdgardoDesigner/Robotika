# Panduan Lengkap: Menjalankan Kontrol Gerak MuJoCo, Debugging TF2, dan Visualisasi Sensor Kamera serta Lidar di RViz2 (ROS 2 Jazzy)

Dokumen ini merangkum seluruh alur kerja secara runtut dan terperinci—mulai dari mengaktifkan dan mengintegrasikan simulasi MuJoCo dengan RViz2, menjalankan *node* penggerak lengan dan *gripper* robot, menelusuri penyebab *error* umum di RViz2, memeriksa *frame* transformasi koordinat (`tf2`) dan *topic* aktif lewat terminal, hingga menampilkan gambar kamera dan menyusun konfigurasi visualisasi sensor *lidar* di RViz2.

## Gambaran Arsitektur & Konsep Dasar

Sebelum masuk ke langkah teknis, pahami peran masing-masing komponen agar setiap perintah dan pengaturan yang dilakukan memiliki makna yang jelas:

* **MuJoCo Simulation (`mujoco_lab` / `ros2_ws`)**: Lingkungan simulasi fisika tempat model robot (lengan, *gripper*, kamera, dan *lidar*) berjalan dan berinteraksi dengan *controller* ROS 2.

* **Node `wave_mover` (`mujoco_arm_mover`)**: *Node* ROS 2 kustom yang memublikasikan perintah gerak berulang sehingga lengan dan *gripper* robot bergerak secara otomatis di dalam simulasi.

* **TF2 (`tf2_ros` / `tf2_monitor`)**: Sistem pelacakan posisi dan orientasi antar-rangka koordinat (*coordinate frames*) robot—seperti `base`, `upperarm`, `forearm`, `gripper_base`, `camera_link`, dan `lidar_sensor_frame`—sehingga data sensor dapat diproyeksikan ke ruang koordinat yang tepat.

* **ROS 2 Topics & QoS (`Best Effort` vs `Reliable`)**: Jalur komunikasi data antar-*node*. Sensor kamera memublikasikan gambar mentah ke *topic* seperti `/camera/color/image_raw`. Karena banyak *publisher* sensor simulasi menggunakan kebijakan keandalan (*Reliability Policy*) `Best Effort`, *subscriber* di RViz2 sering kali perlu diselaraskan ke `Best Effort` agar aliran data diterima dengan lancar.

* **RViz2**: Alat visualisasi 3D dan 2D di ROS 2 untuk memantau *Fixed Frame*, *RobotModel*, `Image`, dan `LaserScan` secara *real-time*.

## Mengaktifkan dan Mengintegrasikan MuJoCo dengan RViz2

Agar simulasi MuJoCo, *controller* ROS 2, *node* kontrol, dan RViz2 saling terhubung tanpa masalah *discovery* atau *mismatch* lingkungan, perhatikan urutan aktivasi dan konsistensi lingkungan di setiap terminal.

### 1. Menyamakan Lingkungan Kerja di Setiap Terminal

Setiap terminal yang berinteraksi dengan simulasi atau RViz2 harus berada di lingkungan yang sama (`ros2-env` / *shell* yang sudah di-*source* ke ROS 2 Jazzy dan *workspace* `~/ros2_ws`), serta memiliki variabel `ROS_DOMAIN_ID` yang sama jika Anda mengaturnya.

```
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
echo "ROS_DOMAIN_ID=${ROS_DOMAIN_ID:-0}"

```

* **Tips praktis**: Anda bisa menambahkan baris `source` ke `~/.bashrc` di dalam lingkungan kerja jika ingin otomatis aktif, tetapi selalu pastikan `~/ros2_ws/install/setup.bash` dimuat ulang setelah menjalankan `colcon build`.

### 2. Urutan Mengaktifkan Komponen Agar Terintegrasi dengan Baik

Gunakan urutan berikut agar *topic*, *controller*, dan transformasi TF sudah tersedia saat RViz2 mulai berlangganan (*subscribe*):

1. **Terminal 1 — Jalankan Simulasi MuJoCo & *Controller* ROS 2**:
   Aktifkan simulasi MuJoCo beserta *ros2_control* / *broadcaster* yang memublikasikan `/joint_states`, TF (`base`, `camera_link`, `lidar_sensor_frame`, dll.), dan *topic* sensor (`/camera/color/image_raw`, *scan*/*lidar*, dll.). Pastikan jendela *viewer* MuJoCo terbuka dan simulasi tidak dalam keadaan *pause*.

2. **Verifikasi Koneksi Antar-Node Sebelum Membuka RViz2**:
   Di terminal terpisah yang sudah di-*source*, cek bahwa *topic* utama dan *frame* TF sudah terbit:

```
ros2 topic list
ros2 run tf2_ros tf2_monitor

```

3. **Terminal 2 — Jalankan *Node* Gerak `wave_mover`**:
   Jalankan `ros2 run mujoco_arm_mover wave_mover` agar robot mulai bergerak secara aktif sehingga perubahan *joint* dan sudut pandang sensor dapat langsung diamati.

4. **Terminal 3 — Buka RViz2 (dan Muat Konfigurasi Jika Sudah Ada)**:
   Setelah simulasi dan *publisher* TF/sensor aktif, jalankan RViz2 dari terminal yang sudah di-*source*:

```
rviz2

```

   *(Atau langsung muat konfigurasi tersimpan dengan `rviz2 -d ~/ros2_ws/src/mujoco_arm_mover/config/mujoco_sensors.rviz` jika berkas konfigurasi sudah dibuat).*

### 3. Checklist Integrasi MuJoCo ↔ RViz2

* **Satu *domain* & satu *workspace***: Semua terminal memakai `ROS_DOMAIN_ID` yang sama dan sudah men-*source* `/opt/ros/jazzy/setup.bash` serta `~/ros2_ws/install/setup.bash`.

* **Simulasi berjalan aktif**: *Viewer* MuJoCo tidak *freeze*/*paused*, sehingga *timestamp* dan data sensor terus diperbarui.

* **Konsistensi nama *frame* & *topic***: *Fixed Frame* di RViz2 (`base`) cocok dengan *frame* TF dari MuJoCo, dan *topic* sensor dipilih dari `ros2 topic list` yang aktif.

* **Kecocokan QoS (`Best Effort`)**: *Display* sensor di RViz2 (`Image`, `LaserScan`) memakai `Best Effort` apabila *publisher* simulasi memublikasikan dengan QoS *Best Effort*.

## Prasyarat Lingkungan Kerja

Pastikan lingkungan pengembangan sudah siap sebelum menjalankan perintah:

1. **Simulasi MuJoCo aktif**: Simulasi robot di MuJoCo beserta *controller* ROS 2 sudah berjalan sehingga *topic* status *joint*, kamera, dan/atau *lidar* tersedia.

2. **Lingkungan ROS 2 Jazzy & Workspace ter-*source***: Setiap membuka terminal baru, lakukan *source* pada instalasi ROS 2 Jazzy dan *workspace* (`~/ros2_ws`) agar paket `mujoco_arm_mover` serta *tools* `ros2` terbaca.

```
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash

```

## Tahap 1: Menjalankan Node Penggerak `wave_mover`

Langkah awal adalah mengaktifkan *node* `wave_mover` dari paket `mujoco_arm_mover` agar lengan dan *gripper* mulai bergerak.

### Langkah-langkah

1. Buka terminal di dalam *workspace* (`~/ros2_ws`), pastikan lingkungan ROS 2 Jazzy dan `install/setup.bash` sudah di-*source*.

2. Jalankan *node* `wave_mover`:

```
cd ~/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 run mujoco_arm_mover wave_mover

```

3. Amati log terminal. Jika berhasil, akan muncul pesan status aktif seperti berikut:

```
[INFO] [1796517155.083637059] [wave_mover]: WaveMover aktif: menggerakkan lengan dan gripper...

```

4. Biarkan terminal ini tetap terbuka selama mengamati gerakan robot di *viewer* MuJoCo dan melakukan visualisasi di RViz2.

### Verifikasi Tahap 1

* Log `WaveMover aktif: menggerakkan lengan dan gripper...` tampil tanpa *traceback* atau *crash*.

* Pada *viewer* MuJoCo, lengan robot dan *gripper* terlihat bergerak berayun/berpola sesuai logika *node*.

## Tahap 2: Memantau Aliran Data Joint & Perintah (Opsional / Diagnostik)

Untuk memastikan perintah dan status *joint* benar-benar mengalir di jaringan ROS 2, buka **terminal baru** (jangan menimpa terminal `wave_mover`) lalu jalankan pemeriksaan berikut.

### Langkah-langkah

1. Di terminal kedua, *source* lingkungan ROS 2 Jazzy dan *workspace*:

```
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash

```

2. Periksa status *joint* robot secara sekilas:

```
ros2 topic echo /joint_states --once

```

3. Periksa *topic* perintah posisi (jika menggunakan *position controller*):

```
ros2 topic echo /position_controller/commands --once

```

### Verifikasi Tahap 2

* Perintah `ros2 topic echo /joint_states --once` menampilkan data posisi/kecepatan *joint* yang berubah seiring gerak robot.

* Perintah `ros2 topic echo /position_controller/commands --once` menampilkan pesan array nilai perintah gerak tanpa *error* *topic* tidak ditemukan.

## Tahap 3: Membuka RViz2 dan Mengatasi Error `Fixed Frame`

Saat RViz2 pertama kali dibuka, nilai bawaan **Fixed Frame** sering kali diatur ke `map`. Jika *frame* `map` tidak dipublikasikan oleh sistem TF simulasi, RViz2 akan menampilkan pesan *error* pada **Global Status**.

### Catatan Trial & Error yang Sering Terjadi pada Fixed Frame

* **Menggunakan `map` (bawaan awal)**: Memunculkan pesan *error* `Frame [map] does not exist` karena tidak ada *broadcaster* yang memublikasikan *frame* `map`.

* **Salah ketik / tergabung dua teks (misalnya `map base_link`)**: Jika teks lama tidak terhapus bersih sebelum mengetik nama *frame* baru, RViz2 akan mencari *frame* yang nama literalnya mengandung spasi/gabungan tersebut (`Frame [map base_link...] does not exist`).

* **Menggunakan `base_link` ketika robot memakai `base`**: Jika model/simulasi menggunakan `base` sebagai *frame* utama dan bukan `base_link`, maka mengisi `base_link` juga akan memunculkan `Frame [base_link] does not exist`.

### Langkah-langkah Memeriksa Frame Aktif dengan `tf2_monitor`

1. Di terminal yang sudah di-*source*, jalankan `tf2_monitor` untuk mengetahui nama *frame* koordinat yang benar-benar aktif pada simulasi:

```
ros2 run tf2_ros tf2_monitor

```

2. Perhatikan daftar `Frames:` pada *output* `tf2_monitor` (misalnya `base`, `camera_link`, `camera_color_frame`, `camera_color_optical_frame`, `lidar_sensor_frame`, `upperarm`, `forearm`, `gripper_base`, dan seterusnya).

3. Catat nama *frame* dasar yang aktif—dalam konfigurasi ini, *frame* utamanya adalah **`base`**.

4. Tekan `Ctrl + C` pada terminal `tf2_monitor` setelah mendapatkan informasi *frame* yang dibutuhkan.

### Langkah-langkah Mengatur Fixed Frame di RViz2

1. Pada jendela **RViz2**, lihat panel **Displays** di sisi kiri di bawah bagian **Global Options**.

2. Klik pada nilai di sebelah kanan **Fixed Frame**.

3. Hapus seluruh teks lama hingga bersih (pastikan tidak ada sisa karakter atau spasi berlebih).

4. Ketik **`base`** lalu tekan tombol **`Enter`**.

### Verifikasi Tahap 3

* Pada bagian **Global Status**, status **Fixed Frame** berubah menjadi tanda centang hijau dengan tulisan **`OK`**.

* Pesan *error* `Frame [...] does not exist` menghilang dan *Grid* tampil normal di *viewport*.

## Tahap 4: Menemukan Topic Kamera Aktif dan Menampilkan Gambar di RViz2

Setelah **Fixed Frame** bernilai `base` dan berstatus `OK`, langkah berikutnya adalah menghubungkan *display* **Image** ke *topic* kamera yang sesuai.

### Langkah-langkah Mencari Topic Kamera di Terminal

1. Jalankan perintah berikut di terminal yang sudah di-*source* untuk menyaring *topic* terkait kamera dan gambar:

```
ros2 topic list | grep -E "image|camera"

```

2. Periksa hasil keluaran *topic*. Contoh *topic* yang muncul antara lain:

```
/camera/aligned_depth_to_color/image_raw
/camera/color/camera_info
/camera/color/image_raw

```

3. Pilih **`/camera/color/image_raw`** sebagai *topic* utama untuk gambar warna (RGB) mentah.

### Langkah-langkah Mengatur Display `Image` di RViz2

1. Pada panel **Displays** di sebelah kiri, klik tombol **Add** di bagian bawah.

2. Pilih **Image** lalu klik **OK** (atau pilih langsung melalui menu *topic* di bawah cabang `/color` -> `/image_raw` -> **Image**).

3. Jika muncul *error* `Error subscribing: Empty topic name` pada baris **Topic**, klik tanda panah kecil (`▸`) di sebelah kiri **Topic** untuk membuka sub-pengaturannya.

4. Pada kolom *topic* / **Value**, pilih atau ketik **`/camera/color/image_raw`** lalu tekan **`Enter`**.

5. Ubah **Reliability Policy** (di bawah pengaturan *Topic*) dari `Reliable` menjadi **`Best Effort`**.

6. Jika ada item **Image** atau **Camera** duplikat/tidak terpakai (kotak centang kosong), klik item tersebut lalu tekan tombol **Remove** agar panel **Displays** tetap rapi.

### Verifikasi Tahap 4

* Status merah pada item **Image** dan **Topic** menghilang.

* *Frame* gambar kamera dari simulasi MuJoCo tampil secara *real-time* pada panel **Image** di RViz2.

## Tahap 5: Memeriksa Topic Lidar & Menyusun Konfigurasi `LaserScan` di RViz2

Selain kamera, *frame* `lidar_sensor_frame` juga terdeteksi pada `tf2_monitor`. Untuk memvisualisasikan data pindaian laser (*lidar*), gunakan *display* **LaserScan**.

### Langkah-langkah Mencari Topic Lidar / Scan di Terminal

1. Jalankan perintah berikut di terminal yang sudah di-*source* untuk mengecek apakah ada *topic* *scan* atau *lidar* yang sedang terbit:

```
ros2 topic list | grep -iE "scan|lidar"

```

2. Catat nama *topic* bertipe `sensor_msgs/msg/LaserScan` (misalnya `/scan` atau nama *topic* lidar lain yang aktif di simulasi). Anda juga bisa mengecek tipe pesan *topic*-nya dengan:

```
ros2 topic info /scan

```

*(Ganti `/scan` dengan nama topic lidar aktual jika berbeda).*

### Langkah-langkah Mengatur Display `LaserScan` di RViz2

1. Pastikan item **LaserScan** sudah ditambahkan di panel **Displays** (jika belum, klik **Add** -> pilih **LaserScan** -> klik **OK**), dan pastikan kotak centangnya aktif (`[✓]`).

2. Klik tanda panah kecil (`▸`) di sebelah kiri **LaserScan** untuk membuka parameternya.

3. Pada baris **Topic**, pilih *topic* lidar/scan yang aktif di simulasi.

4. Di bawah pengaturan **Topic**, atur **Reliability Policy** menjadi **`Best Effort`** jika data tidak muncul atau *publisher* menggunakan QoS *Best Effort*.

5. Sesuaikan tampilan visual titik pindaian di *viewport* 3D:

   * **Size (m)**: atur misalnya ke `0.03` atau `0.05` agar titik laser terlihat jelas.

   * **Color Transformer**: pilih mode warna yang diinginkan (misalnya `FlatColor` atau `Intensity`).

### Verifikasi Tahap 5

* Tidak ada status *error* merah pada item **LaserScan**.

* Titik-titik pindaian lidar terproyeksikan terhadap **Fixed Frame** `base` (melalui transformasi ke `lidar_sensor_frame`) pada *viewport* 3D RViz2.

## Menyimpan Konfigurasi RViz2 & Menutup Sesi dengan Bersih

Setelah semua *display* berfungsi sesuai kebutuhan, simpan tata letak RViz2 dan hentikan proses yang berjalan saat sesi latihan selesai.

### Menyimpan Konfigurasi RViz2

1. Di jendela **RViz2**, klik menu **File** di pojok kiri atas, lalu pilih **Save Config As...** (atau **Save Config** jika sudah pernah disimpan).

2. Simpan berkas konfigurasi (misalnya di `~/ros2_ws/src/mujoco_arm_mover/config/mujoco_sensors.rviz` atau lokasi pilihan Anda) agar pengaturan **Fixed Frame: base**, **Image (`/camera/color/image_raw`, `Best Effort`)**, dan **LaserScan** tidak perlu diatur ulang dari awal.

### Menghentikan Node & Merapikan File Latihan

1. Kembali ke terminal tempat `wave_mover` berjalan, lalu tekan **`Ctrl + C`** untuk menghentikan *node* secara bersih.

2. Hentikan pula `rviz2` (tutup jendela atau tekan `Ctrl + C` di terminal peluncurnya) dan perintah *monitoring* lain jika sudah selesai.

3. Jika sebelumnya Anda mengubah berkas konfigurasi latihan `site_velocity_controllers.yaml` dan memiliki cadangan `.bak`, kembalikan dari cadangan bila diperlukan:

```
cp /home/edgar234/ros2_ws/src/mujoco_ros2_control/mujoco_ros2_control_tests/config/site_velocity_controllers.yaml.bak /home/edgar234/ros2_ws/src/mujoco_ros2_control/mujoco_ros2_control_tests/config/site_velocity_controllers.yaml

```

### Verifikasi Akhir Sesi

* *Node* `wave_mover` berhenti tanpa pesan *error* yang tidak wajar.

* Berkas konfigurasi `.rviz` tersimpan dan berkas latihan `site_velocity_controllers.yaml` sesuai dengan kondisi cadangannya.

## Ringkasan Cepat Command & Troubleshooting

| Kebutuhan / Gejala | Command / Tindakan | Penyebab & Catatan | 
| ----- | ----- | ----- | 
| Menjalankan *node* gerak robot | `ros2 run mujoco_arm_mover wave_mover` | Menggerakkan lengan & *gripper* di MuJoCo | 
| Mengecek *joint states* | `ros2 topic echo /joint_states --once` | Memastikan posisi *joint* terpublikasi | 
| Mengecek daftar *frame* TF | `ros2 run tf2_ros tf2_monitor` | Menemukan *frame* aktif (`base`, `camera_link`, `lidar_sensor_frame`) | 
| `Frame [...] does not exist` di RViz2 | Isi **Fixed Frame** dengan **`base`** lalu tekan `Enter` | Nama *frame* tidak cocok atau ada spasi/teks sisa | 
| Mencari *topic* kamera | `ros2 topic list | grep -E "image|camera"` | Menemukan `/camera/color/image_raw` | 
| `Error subscribing: Empty topic name` | Pilih `/camera/color/image_raw` pada **Topic** | *Display* `Image` belum diarahkan ke *topic* | 
| Gambar kamera tidak muncul (`No Image`) | Ubah **Reliability Policy** ke **`Best Effort`** | Menyamakan profil QoS *subscriber* dengan *publisher* | 
| Mencari *topic* lidar | `ros2 topic list | grep -iE "scan|lidar"` | Memastikan nama *topic* `LaserScan` aktif | 
