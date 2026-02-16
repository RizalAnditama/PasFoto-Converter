import os
import threading
import tkinter as tk
from tkinter import colorchooser, messagebox, ttk
from tkinterdnd2 import DND_FILES, TkinterDnD
from PIL import Image
import pillow_heif
from rembg import remove

# Mendaftarkan opener HEIC agar Pillow bisa membacanya
pillow_heif.register_heif_opener()


class PasFotoApp(TkinterDnD.Tk):
    def __init__(self):
        super().__init__()

        self.title("Konverter Pas Foto 3x4 Pro (Smart Crop)")
        self.geometry("600x530")  # Sedikit dipertinggi
        self.configure(bg="#f0f0f0")

        # Variabel
        self.bg_color_mode = tk.StringVar(value="blue")  # default biru
        self.custom_hex = "#ffffff"
        self.processed_count = 0
        self.total_files = 0

        # --- UI Komponen ---

        # 1. Header
        header_frame = tk.Frame(self, bg="#f0f0f0")
        header_frame.pack(pady=10)
        tk.Label(
            header_frame,
            text="Drag & Drop Foto/Folder di Sini",
            font=("Arial", 14, "bold"),
            bg="#f0f0f0",
        ).pack()
        tk.Label(
            header_frame,
            text="Fitur: Auto-Detect Posisi Subjek & Hapus Background",
            font=("Arial", 10),
            fg="#444",
            bg="#f0f0f0",
        ).pack()
        tk.Label(
            header_frame,
            text="Output: 3x4 cm High-Res | Format: JPG",
            font=("Arial", 9),
            fg="#666",
            bg="#f0f0f0",
        ).pack()

        # 2. Area Drag & Drop
        self.drop_frame = tk.LabelFrame(
            self, text=" Area Drop ", bg="white", width=500, height=150
        )
        self.drop_frame.pack(pady=10, padx=20, fill="x")
        self.drop_frame.pack_propagate(False)

        self.drop_label = tk.Label(
            self.drop_frame,
            text="Seret file atau folder ke sini...",
            bg="white",
            fg="#aaa",
            font=("Arial", 12),
        )
        self.drop_label.pack(expand=True, fill="both")

        # Mengaktifkan Drag & Drop
        self.drop_label.drop_target_register(DND_FILES)
        self.drop_label.dnd_bind("<<Drop>>", self.handle_drop)

        # 3. Pilihan Background
        self.options_frame = tk.LabelFrame(
            self, text=" Pilihan Background ", bg="#f0f0f0"
        )
        self.options_frame.pack(pady=5, padx=20, fill="x")

        tk.Radiobutton(
            self.options_frame,
            text="Biru (Standar)",
            variable=self.bg_color_mode,
            value="blue",
            command=self.toggle_color_btn,
            bg="#f0f0f0",
        ).pack(side="left", padx=10)
        tk.Radiobutton(
            self.options_frame,
            text="Merah (Standar)",
            variable=self.bg_color_mode,
            value="red",
            command=self.toggle_color_btn,
            bg="#f0f0f0",
        ).pack(side="left", padx=10)
        tk.Radiobutton(
            self.options_frame,
            text="Custom",
            variable=self.bg_color_mode,
            value="custom",
            command=self.toggle_color_btn,
            bg="#f0f0f0",
        ).pack(side="left", padx=10)

        self.btn_color_picker = tk.Button(
            self.options_frame,
            text="Pilih Warna",
            state="disabled",
            command=self.choose_color,
        )
        self.btn_color_picker.pack(side="left", padx=10)

        # 4. Progress & Log
        self.progress = ttk.Progressbar(
            self, orient="horizontal", length=100, mode="determinate"
        )
        self.progress.pack(pady=10, padx=20, fill="x")

        self.status_label = tk.Label(self, text="Siap...", bg="#f0f0f0", anchor="w")
        self.status_label.pack(fill="x", padx=20, pady=(0, 10))

    def _set_status(self, text):
        self.status_label.config(text=text)

    def _set_progress(self, value=None, maximum=None):
        if maximum is not None:
            self.progress["maximum"] = maximum
        if value is not None:
            self.progress["value"] = value

    def _set_color_picker_state(self, state):
        self.btn_color_picker.config(state=state)

    def _ui(self, func, *args, **kwargs):
        self.after(0, lambda: func(*args, **kwargs))

    def toggle_color_btn(self):
        if self.bg_color_mode.get() == "custom":
            self.btn_color_picker.config(state="normal")
        else:
            self.btn_color_picker.config(state="disabled")

    def choose_color(self):
        color = colorchooser.askcolor()[1]
        if color:
            self.custom_hex = color
            self.btn_color_picker.config(bg=color)

    def get_target_color(self):
        mode = self.bg_color_mode.get()
        if mode == "blue":
            return (0, 144, 255)  # Standar Biru Pas Foto
        elif mode == "red":
            return (219, 21, 20)  # Standar Merah Pas Foto
        else:
            h = self.custom_hex.lstrip("#")
            return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))

    def handle_drop(self, event):
        files_data = event.data
        if files_data.startswith("{") and files_data.endswith("}"):
            files_list = self.tk.splitlist(files_data)
        else:
            files_list = files_data.split()

        target_files = []
        for path in files_list:
            path = path.strip("{}")
            if os.path.isdir(path):
                for root, dirs, files in os.walk(path):
                    for file in files:
                        if file.lower().endswith(
                            (".png", ".jpg", ".jpeg", ".heic", ".webp")
                        ):
                            target_files.append(os.path.join(root, file))
            elif os.path.isfile(path) and path.lower().endswith(
                (".png", ".jpg", ".jpeg", ".heic", ".webp")
            ):
                target_files.append(path)

        if not target_files:
            messagebox.showwarning(
                "Info", "Tidak ada file gambar yang valid ditemukan."
            )
            return

        threading.Thread(
            target=self.process_batch, args=(target_files,), daemon=True
        ).start()

    def process_batch(self, files):
        self.total_files = len(files)
        self.processed_count = 0
        self._ui(self._set_progress, 0, self.total_files)
        self._ui(self._set_color_picker_state, "disabled")  # Kunci UI saat proses

        target_bg_color = self.get_target_color()
        output_dir = os.path.join(os.path.dirname(files[0]), "Output_PasFoto")
        os.makedirs(output_dir, exist_ok=True)

        try:
            for i, file_path in enumerate(files, start=1):
                filename = os.path.basename(file_path)
                # Update status dengan persentase
                percent = int((i / self.total_files) * 100)
                status_text = (
                    f"Memproses [{percent}%]: {filename} "
                    "(Sedang menghapus background & smart crop...)"
                )
                self._ui(self._set_status, status_text)

                try:
                    self.convert_to_pasfoto(file_path, output_dir, target_bg_color)
                except Exception as e:
                    print(f"Error {filename}: {e}")

                self.processed_count += 1
                self._ui(self._set_progress, self.processed_count, None)
        finally:
            done_text = (
                "Selesai! "
                f"{self.processed_count} foto tersimpan di folder 'Output_PasFoto'."
            )
            self._ui(self._set_status, done_text)
            self._ui(self._set_progress, 0, None)
            self._ui(self.toggle_color_btn)  # Buka kunci UI
            self._ui(
                messagebox.showinfo,
                "Selesai",
                f"Proses selesai.\nOutput: {output_dir}",
            )

    # ==========================================
    # BAGIAN INI DIPERBARUI UNTUK SMART CROP
    # ==========================================
    def convert_to_pasfoto(self, input_path, output_dir, bg_color):
        # 1. Buka Gambar
        with Image.open(input_path) as img:
            original_img = img.convert("RGBA")

        # 2. Hapus Background (AI Segmentation)
        # Hasilnya adalah subjek dengan latar belakang transparan
        no_bg_img = remove(original_img)

        # 3. SMART CROP LOGIC
        # Cari bounding box (kotak pembatas) dari area yang TIDAK transparan (subjeknya)
        # Gunakan threshold alpha kecil untuk menghindari pinggiran tipis transparan.
        alpha = no_bg_img.split()[3]
        mask = alpha.point(lambda p: 255 if p > 10 else 0)
        bbox = mask.getbbox()

        if not bbox:
            print(f"Warning: Tidak ada subjek terdeteksi di {input_path}")
            return

        subj_left, subj_top, subj_right, subj_bottom = bbox

        # Ambil subjek tanpa transparansi di sekitar bahu/tubuh.
        subject = no_bg_img.crop((subj_left, subj_top, subj_right, subj_bottom))

        # Tentukan Rasio Target (3:4)
        TARGET_RATIO = 3 / 4

        # 4. Skala subjek agar lebar persis sama dengan lebar foto 3x4.
        base_width = 1200
        target_height = int(base_width / TARGET_RATIO)
        scale_w = base_width / float(subject.size[0])
        scaled_h = int(subject.size[1] * scale_w)
        subject_scaled = subject.resize(
            (base_width, scaled_h), Image.Resampling.LANCZOS
        )

        # 5. Buat Background Warna Baru sesuai ukuran 3x4.
        new_bg = Image.new("RGBA", (base_width, target_height), bg_color + (255,))

        # 6. Jika tinggi subjek melebihi canvas, crop dari atas agar bawah tetap menempel.
        if scaled_h > target_height:
            subject_scaled = subject_scaled.crop(
                (0, scaled_h - target_height, base_width, scaled_h)
            )
            y_offset = 0
        else:
            y_offset = target_height - scaled_h

        # Tempelkan subjek menempel bawah.
        new_bg.alpha_composite(subject_scaled, (0, y_offset))
        final_rgb = new_bg.convert("RGB")  # Convert ke RGB untuk JPG

        # 7. Simpan
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        output_filename = f"{base_name}_3x4.jpg"
        save_path = os.path.join(output_dir, output_filename)

        # Simpan dengan kualitas maksimal
        final_rgb.save(save_path, quality=95, optimize=True, subsampling=0)


if __name__ == "__main__":
    app = PasFotoApp()
    app.mainloop()
