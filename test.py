import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import pypandoc
import os
import subprocess
import re
import tempfile
import shutil
import glob
import sys

# Auto-detect MiKTeX path
MIKTEX_PATHS = [
    r"C:\Program Files\MiKTeX\miktex\bin\x64",
    r"C:\Program Files (x86)\MiKTeX\miktex\bin",
    os.path.expanduser(r"~\AppData\Local\Programs\MiKTeX\miktex\bin\x64"),
]
for miktex_path in MIKTEX_PATHS:
    if os.path.isdir(miktex_path) and miktex_path not in os.environ.get("PATH", ""):
        os.environ["PATH"] = miktex_path + os.pathsep + os.environ.get("PATH", "")
        break

# Auto-detect Poppler path (dibutuhkan oleh pdf2image untuk konversi PDF→PNG)
POPPLER_PATHS = [
    r"C:\poppler\poppler-24.08.0\Library\bin",
    r"C:\Program Files\poppler\Library\bin",
    r"C:\Program Files\poppler\bin",
    os.path.expanduser(r"~\poppler\Library\bin"),
]
POPPLER_BIN_PATH = None
for poppler_path in POPPLER_PATHS:
    if os.path.isdir(poppler_path):
        POPPLER_BIN_PATH = poppler_path
        if poppler_path not in os.environ.get("PATH", ""):
            os.environ["PATH"] = poppler_path + os.pathsep + os.environ.get("PATH", "")
        break


class LatexToDocxConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("LaTeX to DOCX Converter")
        self.root.geometry("700x650")
        self.root.configure(bg="#f5f5f5")

        # Variabel Folder Default
        self.output_folder = tk.StringVar(value="C:/konversi")

        # UI Setup
        self.setup_ui()

    def setup_ui(self):
        # Judul
        tk.Label(
            self.root,
            text="📝 Paste Dokumen LaTeX di bawah ini (TikZ didukung!):",
            font=("Arial", 11, "bold"),
            bg="#f5f5f5",
        ).pack(pady=5)

        # Field Paste (ScrolledText)
        self.latex_input = scrolledtext.ScrolledText(
            self.root, wrap=tk.WORD, height=15, font=("Consolas", 10)
        )
        self.latex_input.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)

        # Frame untuk Folder
        folder_frame = tk.Frame(self.root, bg="#f5f5f5")
        folder_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(folder_frame, text="Simpan di:", bg="#f5f5f5").pack(side=tk.LEFT)
        tk.Entry(folder_frame, textvariable=self.output_folder, width=50).pack(
            side=tk.LEFT, padx=5
        )
        tk.Button(folder_frame, text="Pilih Folder", command=self.browse_folder).pack(
            side=tk.LEFT
        )

        # Frame Tombol
        btn_frame = tk.Frame(self.root, bg="#f5f5f5")
        btn_frame.pack(fill=tk.X, padx=10, pady=5)

        # Tombol Konversi
        self.btn_convert = tk.Button(
            btn_frame,
            text="🔄 KONVERSI SEKARANG",
            command=self.convert_document,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            pady=8,
        )
        self.btn_convert.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        # Tombol Contoh TikZ
        self.btn_example = tk.Button(
            btn_frame,
            text="📐 Contoh TikZ",
            command=self.insert_tikz_example,
            bg="#2196F3",
            fg="white",
            font=("Arial", 10, "bold"),
            pady=8,
        )
        self.btn_example.pack(side=tk.LEFT, padx=(5, 0))

        # Log Area
        tk.Label(
            self.root,
            text="📋 Log Proses:",
            font=("Arial", 9, "bold"),
            bg="#f5f5f5",
            anchor="w",
        ).pack(padx=10, anchor="w")

        self.log_area = scrolledtext.ScrolledText(
            self.root,
            wrap=tk.WORD,
            height=6,
            font=("Consolas", 9),
            bg="#1e1e1e",
            fg="#00ff00",
            state=tk.DISABLED,
        )
        self.log_area.pack(padx=10, pady=(2, 10), fill=tk.X)

    def log(self, message):
        """Tambahkan pesan ke log area."""
        self.log_area.config(state=tk.NORMAL)
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state=tk.DISABLED)
        self.root.update_idletasks()

    def browse_folder(self):
        selected_directory = filedialog.askdirectory()
        if selected_directory:
            self.output_folder.set(selected_directory)

    def insert_tikz_example(self):
        """Masukkan contoh kode TikZ ke dalam input area."""
        example = r"""\documentclass{article}
\usepackage{tikz}
\usetikzlibrary{shapes.geometric, arrows.meta, positioning}

\begin{document}

Berikut adalah contoh diagram flowchart menggunakan TikZ:

\begin{tikzpicture}[
    node distance=2cm,
    startstop/.style={rectangle, rounded corners, minimum width=3cm, minimum height=1cm, text centered, draw=black, fill=red!30},
    process/.style={rectangle, minimum width=3cm, minimum height=1cm, text centered, draw=black, fill=orange!30},
    decision/.style={diamond, minimum width=3cm, minimum height=1cm, text centered, draw=black, fill=green!30},
    arrow/.style={thick, ->, >=Stealth}
]

\node (start) [startstop] {Mulai};
\node (pro1) [process, below of=start] {Proses 1};
\node (dec1) [decision, below of=pro1, yshift=-0.5cm] {Keputusan?};
\node (pro2a) [process, below of=dec1, yshift=-0.5cm] {Proses 2a};
\node (pro2b) [process, right of=dec1, xshift=2cm] {Proses 2b};
\node (stop) [startstop, below of=pro2a] {Selesai};

\draw [arrow] (start) -- (pro1);
\draw [arrow] (pro1) -- (dec1);
\draw [arrow] (dec1) -- node[anchor=east] {Ya} (pro2a);
\draw [arrow] (dec1) -- node[anchor=south] {Tidak} (pro2b);
\draw [arrow] (pro2a) -- (stop);
\draw [arrow] (pro2b) |- (stop);

\end{tikzpicture}

Dan berikut contoh grafik sederhana:

\begin{tikzpicture}
\draw[thick, ->] (0,0) -- (5,0) node[anchor=north] {$x$};
\draw[thick, ->] (0,0) -- (0,4) node[anchor=east] {$y$};
\draw[blue, thick] plot[smooth, domain=0:4] (\x, {0.5*\x*\x/4});
\node at (3, 2.5) {$y = f(x)$};
\filldraw[red] (2, 0.5) circle (2pt) node[anchor=west] {$(2, 0.5)$};
\end{tikzpicture}

\end{document}
"""
        self.latex_input.delete("1.0", tk.END)
        self.latex_input.insert("1.0", example)
        self.log("✅ Contoh TikZ berhasil dimasukkan.")

    def find_tikz_blocks(self, latex_content):
        """Cari semua blok TikZ dalam konten LaTeX."""
        # Pattern untuk mencocokkan \begin{tikzpicture}...\end{tikzpicture}
        pattern = r"(\\begin\{tikzpicture\}.*?\\end\{tikzpicture\})"
        matches = re.findall(pattern, latex_content, re.DOTALL)
        return matches

    def extract_tikz_libraries(self, latex_content):
        """Ekstrak library TikZ yang digunakan."""
        libs = re.findall(r"\\usetikzlibrary\{([^}]+)\}", latex_content)
        return libs

    def extract_tikz_packages(self, latex_content):
        """Ekstrak paket tambahan yang mungkin dibutuhkan TikZ."""
        packages = re.findall(r"\\usepackage(?:\[[^\]]*\])?\{([^}]+)\}", latex_content)
        return packages

    def compile_tikz_to_png(self, tikz_code, tikz_libraries, extra_packages, output_path, index):
        """Kompilasi kode TikZ menjadi gambar PNG."""
        temp_dir = tempfile.mkdtemp(prefix="tikz_")
        tex_file = os.path.join(temp_dir, f"tikz_{index}.tex")
        pdf_file = os.path.join(temp_dir, f"tikz_{index}.pdf")
        png_file = output_path

        # Bangun dokumen LaTeX standalone untuk TikZ
        lib_lines = ""
        if tikz_libraries:
            for lib in tikz_libraries:
                lib_lines += f"\\usetikzlibrary{{{lib}}}\n"

        pkg_lines = ""
        for pkg in extra_packages:
            if pkg not in ("tikz", "inputenc", "fontenc"):
                pkg_lines += f"\\usepackage{{{pkg}}}\n"

        # Gunakan margin yang sangat besar (2cm) agar LaTeX tidak pernah memotong gambar,
        # nanti ruang putih yang berlebih akan dipotong otomatis menggunakan Python (Pillow).
        standalone_tex = f"""\\documentclass[border=2cm]{{standalone}}
\\usepackage[utf8]{{inputenc}}
\\usepackage{{tikz}}
{lib_lines}
{pkg_lines}
\\begin{{document}}
{tikz_code}
\\end{{document}}
"""

        # Tulis file .tex
        with open(tex_file, "w", encoding="utf-8") as f:
            f.write(standalone_tex)

        self.log(f"  📄 Menulis file TeX: {tex_file}")

        # Sanitize PATH untuk pdflatex agar tidak crash (MiKTeX crash jika PATH berisi path ke file .exe)
        env = os.environ.copy()
        if "PATH" in env:
            clean_paths = []
            for p in env["PATH"].split(os.pathsep):
                # Abaikan path yang tidak valid atau menuju file langsung
                if os.path.isdir(p) or p == "":
                    clean_paths.append(p)
            env["PATH"] = os.pathsep.join(clean_paths)

        # Kompilasi dengan pdflatex
        try:
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", f"tikz_{index}.tex"],
                capture_output=True,
                text=True,
                timeout=60,
                cwd=temp_dir,
                env=env,
            )

            if result.returncode != 0:
                self.log(f"  ⚠️ pdflatex warning/error (returncode={result.returncode})")
                # Cek apakah PDF tetap dihasilkan
                if not os.path.exists(pdf_file):
                    self.log(f"  ❌ PDF tidak dihasilkan. Log stdout/stderr pdflatex:")
                    
                    # Print output to log
                    if result.stdout:
                        lines = result.stdout.split("\n")
                        for line in lines[-20:]:  # Tampilkan 20 baris terakhir dari output
                            if line.strip():
                                self.log(f"     {line.rstrip()}")
                    if result.stderr:
                        self.log(f"  ❌ Stderr:")
                        for line in result.stderr.split("\n"):
                            if line.strip():
                                self.log(f"     {line.rstrip()}")

                    shutil.rmtree(temp_dir, ignore_errors=True)
                    return False

            self.log(f"  ✅ PDF berhasil dibuat: {pdf_file}")

        except FileNotFoundError:
            self.log("  ❌ pdflatex tidak ditemukan! Pastikan MiKTeX/TeX Live sudah terinstal.")
            shutil.rmtree(temp_dir, ignore_errors=True)
            return False
        except subprocess.TimeoutExpired:
            self.log("  ❌ Kompilasi pdflatex timeout (>60 detik).")
            shutil.rmtree(temp_dir, ignore_errors=True)
            return False

        # Konversi PDF ke PNG
        try:
            # Coba menggunakan pdf2image (poppler)
            from pdf2image import convert_from_path

            convert_kwargs = {"dpi": 300}
            if POPPLER_BIN_PATH:
                convert_kwargs["poppler_path"] = POPPLER_BIN_PATH
            images = convert_from_path(pdf_file, **convert_kwargs)
            if images:
                img = images[0]
                
                # Auto-crop ruang putih menggunakan Pillow (membuang margin 2cm)
                try:
                    from PIL import Image, ImageChops
                    # Diasumsikan piksel pojok kiri atas (0,0) adalah background color (putih)
                    bg = Image.new(img.mode, img.size, img.getpixel((0,0)))
                    diff = ImageChops.difference(img, bg)
                    # Beri toleransi untuk anti-aliasing
                    diff = ImageChops.add(diff, diff, 2.0, -100)
                    bbox = diff.getbbox()
                    if bbox:
                        # Tambahkan sedikit padding saat crop (misal 30 pixels untuk 300 DPI ~ 2.5mm)
                        padding = 30
                        bbox = (
                            max(0, bbox[0] - padding),
                            max(0, bbox[1] - padding),
                            min(img.width, bbox[2] + padding),
                            min(img.height, bbox[3] + padding)
                        )
                        img = img.crop(bbox)
                except Exception as e:
                    self.log(f"  ⚠️ Gagal auto-crop: {e}")

                img.save(png_file, "PNG")
                self.log(f"  ✅ PNG berhasil dibuat (ter-crop otomatis): {png_file}")
            else:
                self.log("  ❌ Tidak ada gambar yang dihasilkan dari PDF.")
                shutil.rmtree(temp_dir, ignore_errors=True)
                return False

        except ImportError:
            self.log("  ⚠️ pdf2image tidak tersedia, mencoba ImageMagick...")
            # Fallback: gunakan ImageMagick convert
            try:
                subprocess.run(
                    ["magick", "convert", "-density", "300", pdf_file, "-quality", "100", png_file],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                if os.path.exists(png_file):
                    self.log(f"  ✅ PNG berhasil dibuat (ImageMagick): {png_file}")
                else:
                    self.log("  ❌ ImageMagick gagal membuat PNG.")
                    shutil.rmtree(temp_dir, ignore_errors=True)
                    return False
            except FileNotFoundError:
                self.log("  ⚠️ ImageMagick tidak tersedia, mencoba pdftoppm...")
                # Fallback kedua: pdftoppm (bagian dari poppler)
                try:
                    png_prefix = png_file.replace(".png", "")
                    subprocess.run(
                        ["pdftoppm", "-png", "-r", "300", "-singlefile", pdf_file, png_prefix],
                        capture_output=True,
                        text=True,
                        timeout=30,
                    )
                    if os.path.exists(png_file):
                        self.log(f"  ✅ PNG berhasil dibuat (pdftoppm): {png_file}")
                    else:
                        self.log("  ❌ Semua metode konversi PDF→PNG gagal.")
                        self.log("     Instal salah satu: pip install pdf2image, atau ImageMagick, atau Poppler")
                        shutil.rmtree(temp_dir, ignore_errors=True)
                        return False
                except FileNotFoundError:
                    self.log("  ❌ Tidak ada tool konversi PDF→PNG yang tersedia.")
                    self.log("     Instal: pip install pdf2image  (+ Poppler)")
                    shutil.rmtree(temp_dir, ignore_errors=True)
                    return False

        except Exception as e:
            self.log(f"  ❌ Error konversi PDF→PNG: {e}")
            shutil.rmtree(temp_dir, ignore_errors=True)
            return False

        # Bersihkan temp directory
        shutil.rmtree(temp_dir, ignore_errors=True)
        return True

    def process_tikz_in_latex(self, latex_content, folder_path):
        """Proses semua blok TikZ: kompilasi ke PNG dan ganti di LaTeX."""
        tikz_blocks = self.find_tikz_blocks(latex_content)

        if not tikz_blocks:
            self.log("ℹ️ Tidak ada blok TikZ ditemukan, lanjut konversi biasa.")
            return latex_content, []

        self.log(f"🔍 Ditemukan {len(tikz_blocks)} blok TikZ.")

        # Ekstrak library dan paket
        tikz_libraries = self.extract_tikz_libraries(latex_content)
        extra_packages = self.extract_tikz_packages(latex_content)

        if tikz_libraries:
            self.log(f"📚 TikZ libraries: {', '.join(tikz_libraries)}")

        # Buat subfolder untuk gambar TikZ
        tikz_img_folder = os.path.join(folder_path, "tikz_images")
        os.makedirs(tikz_img_folder, exist_ok=True)

        image_paths = []
        modified_content = latex_content

        for i, block in enumerate(tikz_blocks):
            self.log(f"\n🎨 Memproses TikZ blok #{i + 1}...")
            png_filename = f"tikz_gambar_{i + 1}.png"
            png_path = os.path.join(tikz_img_folder, png_filename)

            success = self.compile_tikz_to_png(
                block, tikz_libraries, extra_packages, png_path, i + 1
            )

            if success:
                image_paths.append(png_path)
                # Ganti blok TikZ dengan \includegraphics
                # Gunakan path relatif atau absolut
                png_path_escaped = png_path.replace("\\", "/")
                replacement = (
                    f"\\includegraphics[width=0.8\\textwidth]{{{png_path_escaped}}}"
                )
                modified_content = modified_content.replace(block, replacement)
                self.log(f"  ✅ Blok TikZ #{i + 1} diganti dengan gambar.")
            else:
                self.log(f"  ⚠️ Blok TikZ #{i + 1} gagal dikompilasi, tetap dalam bentuk teks.")

        # Hapus baris \usetikzlibrary dan \usepackage{tikz} karena sudah tidak diperlukan
        modified_content = re.sub(r"\\usetikzlibrary\{[^}]+\}\s*\n?", "", modified_content)
        modified_content = re.sub(r"\\usepackage\{tikz\}\s*\n?", "", modified_content)

        # Pastikan \usepackage{graphicx} ada jika ada gambar
        if image_paths:
            if "\\usepackage{graphicx}" not in modified_content:
                # Tambahkan setelah \documentclass jika ada
                if "\\documentclass" in modified_content:
                    modified_content = re.sub(
                        r"(\\documentclass[^}]*\}(?:\[[^\]]*\])?)",
                        r"\1\n\\usepackage{graphicx}",
                        modified_content,
                        count=1,
                    )
                else:
                    modified_content = "\\usepackage{graphicx}\n" + modified_content

        return modified_content, image_paths

    def convert_document(self):
        latex_content = self.latex_input.get("1.0", tk.END).strip()

        if not latex_content:
            messagebox.showwarning(
                "Peringatan", "Silakan masukkan teks LaTeX terlebih dahulu!"
            )
            return

        folder_path = self.output_folder.get()

        # Buat folder jika belum ada
        if not os.path.exists(folder_path):
            try:
                os.makedirs(folder_path)
            except Exception as e:
                messagebox.showerror("Error", f"Gagal membuat folder: {e}")
                return

        output_file = os.path.join(folder_path, "hasil_konversi.docx")

        # Disable tombol selama proses
        self.btn_convert.config(state=tk.DISABLED, text="⏳ Memproses...")
        self.root.update_idletasks()

        try:
            self.log("=" * 50)
            self.log("🚀 Memulai konversi LaTeX → DOCX")
            self.log("=" * 50)

            # Proses TikZ jika ada
            processed_content, image_paths = self.process_tikz_in_latex(
                latex_content, folder_path
            )

            if image_paths:
                self.log(f"\n📸 Total gambar TikZ yang dihasilkan: {len(image_paths)}")

            # Melakukan konversi menggunakan pypandoc
            self.log("\n📝 Mengonversi LaTeX ke DOCX dengan Pandoc...")

            # Siapkan extra args untuk pandoc
            extra_args = []

            # Jika ada gambar, tambahkan resource path
            if image_paths:
                tikz_img_folder = os.path.join(folder_path, "tikz_images")
                extra_args.append(f"--resource-path={tikz_img_folder}")
                # Gunakan --extract-media agar gambar ter-embed di DOCX
                extra_args.append(f"--extract-media={folder_path}")

            pypandoc.convert_text(
                processed_content,
                "docx",
                format="latex",
                outputfile=output_file,
                extra_args=extra_args,
            )

            self.log(f"✅ File berhasil dikonversi ke: {output_file}")

            if image_paths:
                self.log(f"📁 Gambar TikZ tersimpan di: {os.path.join(folder_path, 'tikz_images')}")

            # Beritahu user
            messagebox.showinfo(
                "Sukses", f"File berhasil dikonversi ke:\n{output_file}"
            )

            # Membuka file secara otomatis
            os.startfile(output_file)

        except RuntimeError as e:
            self.log(f"❌ Pandoc Error: {e}")
            messagebox.showerror(
                "Pandoc Error", f"Pastikan Pandoc sudah terinstal!\n\nError: {e}"
            )
        except Exception as e:
            self.log(f"❌ Error: {e}")
            messagebox.showerror("Error", f"Terjadi kesalahan: {e}")
        finally:
            self.btn_convert.config(state=tk.NORMAL, text="🔄 KONVERSI SEKARANG")


if __name__ == "__main__":
    root = tk.Tk()
    app = LatexToDocxConverter(root)
    root.mainloop()