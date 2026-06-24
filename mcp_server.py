import os
import pandas as pd
from typing import Optional
from fastmcp import FastMCP

# Inisialisasi FastMCP server
mcp = FastMCP("ExcelAnalyticsMCP")

# Path ke data Excel (menggunakan path absolut relatif terhadap lokasi script)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data_penjualan.xlsx")

# Mekanisme simple caching untuk DataFrame
_cached_df = None

def load_data() -> pd.DataFrame:
    """Utility function to load data with basic caching and error handling."""
    if not os.path.exists(DATA_FILE):
        raise FileNotFoundError(f"File data '{DATA_FILE}' tidak ditemukan. Pastikan file tersedia.")
    try:
        # Load the data dari Excel
        df = pd.read_excel(DATA_FILE, engine='openpyxl')
        return df
    except Exception as e:
        raise ValueError(f"Error membaca file Excel: {e}")

def get_dataframe() -> pd.DataFrame:
    """Mengambil DataFrame dari cache atau load ulang jika belum ada."""
    global _cached_df
    if _cached_df is None:
        _cached_df = load_data()
    return _cached_df

@mcp.resource("sales://data")
def read_sales_data() -> str:
    """
    Mengekspos seluruh data mentah dari Excel sebagai resource.
    Format yang dikembalikan adalah string CSV.
    """
    try:
        df = get_dataframe()
        return df.to_csv(index=False)
    except Exception as e:
        return f"Gagal membaca resource data penjualan: {e}"

@mcp.tool()
def analyze_excel_data(analysis_type: str, limit: Optional[int] = 5, group_by: Optional[str] = None) -> str:
    """
    Melakukan analisis data penjualan secara dinamis berdasarkan parameter dari Claude.
    
    Args:
        analysis_type (str): Tipe analisis yang ingin dijalankan. Pilihan valid:
            - "summary": Mengembalikan ringkasan total omzet, total transaksi, dan perbandingan dengan target.
            - "top_products": Mengembalikan top produk berdasarkan omzet tertinggi.
            - "top_customers": Mengembalikan top customer berdasarkan omzet tertinggi.
            - "sales_trend": Mengembalikan tren omzet harian berdasarkan tanggal.
            - "sales_performance": Mengembalikan rangking performa setiap sales team.
        limit (int, optional): Batasan jumlah baris data yang dikembalikan (contoh: top 5). Default adalah 5.
        group_by (str, optional): Nama kolom tambahan untuk melakukan grouping kustom jika dibutuhkan.
        
    Returns:
        str: Hasil analisis yang sudah diformat ke dalam bentuk Markdown text atau Markdown Table.
    """
    try:
        df = get_dataframe()
    except Exception as e:
        return f"Error saat membaca data: {e}"

    if df.empty:
        return "Data Excel kosong atau tidak bisa diproses."

    if analysis_type == "summary":
        total_omzet = df['Total_Omzet'].sum()
        total_target = df['Target_Sales'].sum()
        total_transaksi = len(df)
        achievement = (total_omzet / total_target) * 100 if total_target > 0 else 0
        
        summary_md = f"### Ringkasan Penjualan\n\n"
        summary_md += f"- **Total Transaksi**: {total_transaksi} transaksi\n"
        summary_md += f"- **Total Target**: Rp {total_target:,.0f}\n"
        summary_md += f"- **Total Omzet Aktual**: Rp {total_omzet:,.0f}\n"
        summary_md += f"- **Persentase Pencapaian**: {achievement:.2f}%\n"
        return summary_md

    elif analysis_type == "top_products":
        grouped = df.groupby('Produk')['Total_Omzet'].sum().reset_index()
        grouped = grouped.sort_values(by='Total_Omzet', ascending=False).head(limit)
        return "### Top Produk (Berdasarkan Omzet)\n\n" + grouped.to_markdown(index=False)

    elif analysis_type == "top_customers":
        grouped = df.groupby('Customer')['Total_Omzet'].sum().reset_index()
        grouped = grouped.sort_values(by='Total_Omzet', ascending=False).head(limit)
        return "### Top Customer (Berdasarkan Omzet)\n\n" + grouped.to_markdown(index=False)

    elif analysis_type == "sales_trend":
        grouped = df.groupby('Tanggal')['Total_Omzet'].sum().reset_index()
        grouped = grouped.sort_values(by='Tanggal')
        if limit:
            grouped = grouped.head(limit)
        return "### Tren Penjualan Harian\n\n" + grouped.to_markdown(index=False)
        
    elif analysis_type == "sales_performance":
        grouped = df.groupby('Nama_Sales').agg(
            Total_Omzet=('Total_Omzet', 'sum'),
            Target_Sales=('Target_Sales', 'sum'),
            Total_Transaksi=('ID_Transaksi', 'count')
        ).reset_index()
        grouped['Pencapaian (%)'] = (grouped['Total_Omzet'] / grouped['Target_Sales']) * 100
        grouped = grouped.sort_values(by='Total_Omzet', ascending=False).head(limit)
        return "### Performa Tim Sales\n\n" + grouped.to_markdown(index=False)

    elif group_by and group_by in df.columns:
        # Jika ada group_by dinamis di luar tipe standar
        grouped = df.groupby(group_by)['Total_Omzet'].sum().reset_index()
        grouped = grouped.sort_values(by='Total_Omzet', ascending=False).head(limit)
        return f"### Analisis Berdasarkan {group_by}\n\n" + grouped.to_markdown(index=False)

    else:
        return f"Tipe analisis '{analysis_type}' tidak dikenali, atau kolom group_by '{group_by}' tidak ada di data."

if __name__ == "__main__":
    # Jalankan server
    # Untuk Claude Desktop, Anda bisa menggunakan perintah fastmcp
    # Contoh di terminal: fastmcp run mcp_server.py
    mcp.run()
