import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import pypandoc
import os
import subprocess

class LatexToDocxConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("LaTeX to DOCX Converter")
        self.root.geometry("600x500")

        # Variabel Folder Default
        self.output_folder = tk.StringVar(value="C:/konversi")
        
        # UI Setup
        self.setup_ui()

    def setup_ui(self):
        # Judul
        tk.Label(self.root, text="Paste Dokumen LaTeX di bawah ini:", font=("Arial", 10, "bold")).pack(pady=5)

        # Field Paste (ScrolledText)
        self.latex_input = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, height=15)
        self.latex_input.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)

        # Frame untuk Folder
        folder_frame = tk.Frame(self.root)
        folder_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(folder_frame, text="Simpan di:").pack(side=tk.LEFT)
        tk.Entry(folder_frame, textvariable=self.output_folder, width=50).pack(side=tk.LEFT, padx=5)
        tk.Button(folder_frame, text="Pilih Folder", command=self.browse_folder).pack(side=tk.LEFT)

        # Tombol Konversi
        self.btn_convert = tk.Button(
            self.root, 
            text="KONVERSI SEKARANG", 
            command=self.convert_document,
            bg="#4CAF50", 
            fg="white", 
            font=("Arial", 10, "bold"),
            pady=10
        )
        self.btn_convert.pack(fill=tk.X, padx=10, pady=10)

    def browse_folder(self):
        selected_directory = filedialog.askdirectory()
        if selected_directory:
            self.output_folder.set(selected_directory)

    def convert_document(self):
        latex_content = self.latex_input.get("1.0", tk.END).strip()
        
        if not latex_content:
            messagebox.showwarning("Peringatan", "Silakan masukkan teks LaTeX terlebih dahulu!")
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

        try:
            # Melakukan konversi menggunakan pypandoc
            # format='latex' adalah sumber, to='docx' adalah tujuan
            pypandoc.convert_text(latex_content, 'docx', format='latex', outputfile=output_file)
            
            # Beritahu user
            messagebox.showinfo("Sukses", f"File berhasil dikonversi ke:\n{output_file}")
            
            # Membuka file secara otomatis
            os.startfile(output_file)

        except RuntimeError as e:
            messagebox.showerror("Pandoc Error", f"Pastikan Pandoc sudah terinstal!\n\nError: {e}")
        except Exception as e:
            messagebox.showerror("Error", f"Terjadi kesalahan: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = LatexToDocxConverter(root)
    root.mainloop()