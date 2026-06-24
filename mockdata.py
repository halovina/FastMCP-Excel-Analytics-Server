import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# 1. Set seed untuk konsistensi data
np.random.seed(42)

# 2. Definisikan master data retail
customers = ["Toko Kelontong Berkah", "Supermarket Utama", "CV Maju Jaya", "Distributor Sentosa", "Toko Makmur"]
products = {
    "Beras Premium 5kg": 65000,
    "Minyak Goreng 2L": 38000,
    "Gula Pasir 1kg": 17500,
    "Mie Instan Dus": 115000,
    "Susu UHT 1L": 18500
}
sales_team = ["Andi Wijaya", "Budi Santoso", "Citra Dewi", "Dedi Kurniawan"]

# 3. Generate 100 baris data
num_rows = 100
start_date = datetime(2026, 6, 1)

data = []
for i in range(1, num_rows + 1):
    trx_id = f"TRX-{i:03d}"
    # Random tanggal antara 1 - 15 Juni 2026
    date_offset = np.random.randint(0, 15)
    current_date = start_date + timedelta(days=date_offset)
    
    # Distribusi acak untuk entitas
    customer = np.random.choice(customers, p=[0.3, 0.2, 0.2, 0.15, 0.15]) # Berkah & Utama dibuat lebih dominan
    product = np.random.choice(list(products.keys()), p=[0.25, 0.25, 0.2, 0.15, 0.15])
    sales = np.random.choice(sales_team, p=[0.4, 0.2, 0.2, 0.2]) # Andi Wijaya dibuat performa lebih tinggi
    
    # Kuantitas penjualan
    qty = int(np.random.randint(1, 20))
    unit_price = products[product]
    total_omzet = qty * unit_price
    
    # Target penjualan per transaksi (sebagai benchmark performa)
    # Kita set target statis/dinamis untuk perbandingan nanti di Claude
    target_sales = int(np.random.randint(500000, 1500000))
    
    data.append([
        trx_id, 
        current_date.strftime("%Y-%m-%d"), 
        customer, 
        product, 
        qty, 
        unit_price, 
        total_omzet, 
        sales, 
        target_sales
    ])

# 4. Convert ke DataFrame
columns = ["ID_Transaksi", "Tanggal", "Customer", "Produk", "Jumlah", "Harga_Satuan", "Total_Omzet", "Nama_Sales", "Target_Sales"]
df = pd.DataFrame(data, columns=columns)

# 5. Simpan ke file Excel (.xlsx)
file_name = "data_penjualan.xlsx"
df.to_excel(file_name, index=False, sheet_name="Penjualan")

print(f"Berhasil membuat {num_rows} baris data tiruan di file: {file_name}")