# FastMCP Excel Analytics Server

## 1. Summary Project

Proyek ini mengintegrasikan Claude Desktop dengan sebuah **FastMCP Server** (Python) yang bertindak sebagai jembatan data dan analitik. Server ini membaca data penjualan mentah yang bersumber dari file Excel (`data_penjualan.xlsx`), memprosesnya menggunakan Pandas, dan menyediakan data agregat yang siap dikonsumsi oleh Claude Desktop secara dinamis. Tujuannya adalah menjadikan Claude tidak hanya sebagai LLM, tetapi juga sebagai mesin Business Intelligence (BI) dan UI interaktif yang memberikan *insight* naratif dengan akurat berdasarkan kondisi data terkini.

## 2. Desain Arsitektur (High-Level Architecture)

Arsitektur dibagi menjadi tiga komponen utama:

1. **Data Source (Excel)**: File `data_penjualan.xlsx` yang menampung transaksi, kuantitas, target, dan performa sales.
2. **FastMCP Server (Python Service)**: Menggunakan library `fastmcp` dan `pandas` untuk melakukan kalkulasi agregat (Total Omzet, Top Sales, dsb.).
   - Mengekspos resource: `sales://data`
   - Mengekspos tools: `analyze_excel_data`
3. **Claude Desktop (UI & LLM)**: Berinteraksi dengan end-user lewat perintah bahasa natural (Natural Language Processing), mengambil data dari FastMCP via JSON-RPC, dan menampilkannya sebagai narasi, tabel markdown, atau diagram visual.

## 3. Solution

Solusi ini menyelesaikan kebutuhan limit token yang rawan ketika memuat dataset besar di LLM. Dibandingkan memberikan seluruh data .xlsx mentah di *prompt*, **FastMCP Server** mengambil alih pekerjaan komputasi dasar (seperti `grouping` dan agregasi) di tingkat memori Python via `pandas`. Alur kerjanya:

1. User menanyakan performa (misal: "Siapa Top Sales bulan ini?").
2. Claude mengirim argumen (misal: `analysis_type="sales_performance"`) ke tool `analyze_excel_data` milik FastMCP Server.
3. FastMCP membaca `data_penjualan.xlsx` (menggunakan *caching* ringan untuk menekan I/O lag) dan mengembalikan Markdown Table.
4. Claude melengkapi informasi tersebut dengan *insight* naratif yang lebih dalam.

## 4. Instalasi dan Persyaratan

Pastikan Anda menggunakan Python 3.10 ke atas.

**Langkah Instalasi:**

1. Clone / Masuk ke direktori utama projek.

2. Install semua library yang diperlukan (Disarankan menggunakan `venv`):

   ```bash
   pip install fastmcp pandas openpyxl tabulate
   ```

3. Pastikan `data_penjualan.xlsx` berada di direktori yang sama dengan `mcp_server.py` (Gunakan `python mockdata.py` untuk generate mock jika file tidak ada).

4. Integrasikan dengan Claude Desktop. Ada dua cara untuk melakukan ini:

   ### Cara A: Integrasi Otomatis (Menggunakan `fastmcp` CLI)

   Jalankan perintah berikut di terminal Anda untuk mendaftarkan server secara otomatis:

   ```bash
   fastmcp install mcp_server.py --name "ExcelAnalyticsMCP"
   ```

   *Catatan: Perintah ini akan mendeteksi path Python dan secara otomatis menulis konfigurasi ke file pengaturan Claude Desktop Anda.*

   ### Cara B: Integrasi Manual (Mengedit File Konfigurasi)

   Jika Anda ingin mengkonfigurasinya secara manual atau menggunakan virtual environment tertentu, Anda dapat mengedit file konfigurasi Claude Desktop secara langsung.

   1. **Buka file konfigurasi Claude Desktop (**`claude_desktop_config.json`**)** pada komputer Anda:

      - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
      - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

   2. **Tambahkan konfigurasi berikut** ke dalam objek `mcpServers` (pastikan mengganti `/path/to/...` dengan path absolut yang sebenarnya ke environment Python dan file `mcp_server.py` Anda):

      ```json
      {
        "mcpServers": {
          "excel-analytics-mcp": {
            "command": "/path/to/your/venv/bin/python",
            "args": [
              "/path/to/your/project/mcp_server.py"
            ]
          }
        }
      }
      ```

      *Tips: Jika Anda tidak menggunakan venv khusus dan perintah* `python` *atau* `fastmcp` *tersedia secara global, Anda juga dapat menggunakan konfigurasi berikut:*

      ```json
      {
        "mcpServers": {
          "excel-analytics-mcp": {
            "command": "fastmcp",
            "args": [
              "run",
              "/path/to/your/project/mcp_server.py"
            ]
          }
        }
      }
      ```

   3. **Restart Claude Desktop**: Tutup aplikasi Claude Desktop sepenuhnya (Quit) lalu buka kembali agar perubahan konfigurasi diterapkan. Anda akan melihat ikon connector baru di bagian kanan bawah input chat Claude Desktop yang menandakan server MCP telah aktif dan terhubung.

## 5. Library yang Digunakan

- **fastmcp**: Untuk mempermudah pembuatan server MCP secara deklaratif dengan python.
- **pandas**: Untuk melakukan manipulasi data (agregasi, grouping, transformasi) dengan efisien dan optimal.
- **openpyxl**: Engine pembaca file `.xlsx` untuk Pandas.
- **tabulate**: Digunakan oleh Pandas untuk merender DataFrame ke dalam Markdown Table yang bersih, rapi, dan mudah dibaca oleh Claude.

## 6. Prompt untuk Pengujian di Claude Desktop

Setelah FastMCP Server terpasang dan Claude Desktop direstart, Anda bisa memulai percakapan baru di Claude Desktop dan menggunakan *prompt-prompt* pengujian berikut untuk memvalidasi integrasi:

**Pengujian 1: Summary**

> "Tolong berikan ringkasan performa penjualan kita. Apakah target omzet kita tercapai?"

**Pengujian 2: Performa Sales**

> "Tampilkan laporan performa dari masing-masing tim sales. Siapa yang mencapai omzet paling tinggi dibandingkan target mereka?"

**Pengujian 3: Tren dan Produk**

> "Tampilkan tren penjualan harian beserta 3 produk dengan omzet tertinggi. Analisis apakah ada produk tertentu yang sebaiknya kita tingkatkan pemasarannya berdasarkan tren tersebut."