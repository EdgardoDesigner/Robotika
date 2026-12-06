
```markdown
# Panduan Instalasi ROS 2 Jazzy di CachyOS (via Distrobox Ubuntu 24.04)

Dokumentasi ini merangkum langkah-langkah lengkap pemasangan **ROS 2 Jazzy Jalisco** di sistem operasi **CachyOS** menggunakan container **Ubuntu 24.04 LTS** melalui **Distrobox** dan **Podman**, lengkap dengan penyesuaian untuk shell **Fish** dan **Bash**.

---

## 1. Menyiapkan Distrobox & Container Ubuntu 24.04 (Di Host CachyOS)

1. **Perbarui sistem CachyOS dan instal `distrobox` serta `podman`:**
   ```bash
   sudo pacman -Syu distrobox podman

```

*Fungsi:* Memasang alat manajemen container (`podman`) dan integrasi lingkungan Linux (`distrobox`) agar paket resmi ROS 2 berbasis `apt` dapat berjalan tanpa konflik dengan sistem *rolling release* CachyOS.

2. **Buat container Ubuntu 24.04 secara eksplisit:**

```bash
distrobox create --name ros2-env --image docker.io/library/ubuntu:24.04

```

*Fungsi:* Mengunduh *image* resmi Ubuntu 24.04 LTS dan membuat container bernama `ros2-env`. Penulisan alamat *image* secara lengkap memastikan Distrobox tidak menarik *image* default Fedora.
3. **Masuk ke dalam container `ros2-env`:**

```bash
distrobox enter ros2-env

```

*Fungsi:* Mengalihkan sesi terminal ke lingkungan Ubuntu 24.04. Pada kali pertama dijalankan, tunggu proses `Installing basic packages...` hingga selesai dan prompt terminal berubah menjadi `[user@ros2-env ...]`.

---

## 2. Menyiapkan Locale & Repositori Resmi ROS 2 (Di Dalam Container)

1. **Instal utilitas dasar dan aktifkan locale UTF-8:**

```bash
sudo apt update && sudo apt install -y locales curl gnupg lsb-release
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8

```

*Fungsi:* Menjamin dukungan standar karakter UTF-8 agar CLI dan proses log ROS 2 tidak mengalami *error* encoding.
2. **Tambahkan kunci GPG resmi ROS 2:**

```bash
sudo curl -sSL [https://raw.githubusercontent.com/ros/rosdistro/master/ros.key](https://raw.githubusercontent.com/ros/rosdistro/master/ros.key) -o /usr/share/keyrings/ros-archive-keyring.gpg

```

*Fungsi:* Menyimpan kunci kriptografi resmi ROS untuk memverifikasi keaslian paket yang diunduh.
3. **Daftarkan repositori ROS 2 Jazzy (`noble`):**

```bash
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] [http://packages.ros.org/ros2/ubuntu](http://packages.ros.org/ros2/ubuntu) noble main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

```

*Fungsi:* Menambahkan alamat server paket ROS 2 untuk Ubuntu 24.04 (*codename* `noble`) secara langsung sehingga kompatibel dijalankan baik dari shell **Fish** maupun **Bash**.

---

## 3. Instalasi Paket ROS 2 Jazzy & Build Tools

1. **Perbarui indeks paket dan instal `ros-jazzy-desktop`:**

```bash
sudo apt update
sudo apt install -y ros-jazzy-desktop ros-dev-tools python3-colcon-common-extensions

```

*Fungsi:*

* `ros-jazzy-desktop`: Memasang pustaka inti ROS 2 (`rclpy`, `rclcpp`), CLI `ros2`, `rviz2`, `turtlesim`, dan node demo.
* `ros-dev-tools` & `python3-colcon-common-extensions`: Memasang alat kompilasi dan manajemen workspace (`colcon`).

2. **Verifikasi paket terpasang:**

```bash
dpkg -l | grep ros-jazzy

```

*Fungsi:* Memastikan daftar paket `ros-jazzy-*` berstatus `ii` (terinstal penuh) di sistem.

---

## 4. Konfigurasi Environment Shell (Bash & Fish)

Karena `/opt/ros/jazzy/` menggunakan skrip aktivasi berbasis `bash`/`sh`, pastikan environment dimuat melalui shell `bash` di dalam container `ros2-env`:

1. **Masuk ke shell `bash` di dalam container (jika default shell adalah `fish`):**

```bash
bash

```

2. **Muat `setup.bash` dan simpan ke `~/.bashrc`:**

```bash
source /opt/ros/jazzy/setup.bash
echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc

```

*Fungsi:* Mendaftarkan *path* executable dan variabel lingkungan ROS 2 setiap kali membuka sesi `bash` di dalam container.

*(Catatan Opsional untuk Fish Shell: Jika ingin memuat environment langsung dari Fish tanpa mengetik `bash` manual setiap membuka terminal, tambahkan fungsi wrapper di `~/.config/fish/config.fish` atau jalankan `bash` setelah masuk ke `distrobox enter ros2-env`.)*

---

## 5. Verifikasi Instalasi (Uji Komunikasi Node)

1. **Terminal 1 — Jalankan node Publisher (`talker`):**

```bash
distrobox enter ros2-env
bash
ros2 run demo_nodes_cpp talker

```

*Output yang diharapkan:* Terminal mencetak pesan berulang `[INFO] ... [talker]: Publishing: 'Hello World: 1'`, dst.
2. **Terminal 2 — Jalankan node Subscriber (`listener`):**

```bash
distrobox enter ros2-env
bash
ros2 run demo_nodes_py listener

```

*Output yang diharapkan:* Terminal menerima pesan secara *real-time* `[INFO] ... [listener]: I heard: [Hello World: 1]`, dst.
3. **Menghentikan node:** Tekan `Ctrl + C` pada masing-masing terminal.

---

## 6. Catatan Tambahan (GUI & Troubleshooting Singkat)

* **Aplikasi GUI (`rviz2` / `turtlesim`) di sesi Wayland:** Jika tampilan jendela grafis bermasalah di desktop Wayland CachyOS, jalankan dengan variabel environment X11/XWayland:

```bash
QT_QPA_PLATFORM=xcb rviz2

```

* **Error `ros2: command not found`:** Pastikan terminal berada di dalam container (`ros2-env`, bukan host `cachyos-x8664`) dan sudah menjalankan `source /opt/ros/jazzy/setup.bash`.

```

```
