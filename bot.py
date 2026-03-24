import pandas as pd
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import os
from datetime import datetime

FILE_NAME = 'pengeluaran.csv'

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pesan = (
        "Halo! Kirim pengeluaranmu dengan format: Nama Barang Harga\n"
        "Contoh: Kabel Jumper 15000\n\n"
        "Perintah lain:\n"
        "/rekap - Lihat tabel pengeluaran\n"
        "/hapus - Hapus data terakhir\n"
        "/hapus_id <nomor> - Hapus data spesifik (contoh: /hapus_id 3)"
    )
    await update.message.reply_text(pesan)

async def catat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pesan = update.message.text.split()
    try:
        harga = int(pesan[-1])
        item = " ".join(pesan[:-1])
        waktu = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        df_new = pd.DataFrame([[waktu, item, harga]], columns=['Waktu', 'Item', 'Harga'])
        if not os.path.isfile(FILE_NAME):
            df_new.to_csv(FILE_NAME, index=False)
        else:
            df_new.to_csv(FILE_NAME, mode='a', header=False, index=False)
            
        await update.message.reply_text(f"✅ Berhasil dicatat: {item} - Rp{harga:,}")
    except ValueError:
        await update.message.reply_text("❌ Format salah. Contoh yang benar: Nasi Goreng 15000")

async def rekap(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if os.path.isfile(FILE_NAME):
        df = pd.read_csv(FILE_NAME)
        
        if df.empty:
            await update.message.reply_text("Belum ada data pengeluaran.")
            return

        total = df['Harga'].sum()
        
        # Tabel sekarang punya kolom ID
        pesan = "📊 *Rekap Pengeluaran*\n\n```text\n"
        pesan += f"{'ID':<3} | {'TANGGAL':<10} | {'ITEM':<12} | {'HARGA'}\n"
        pesan += "-" * 42 + "\n"
        
        # iterrows() untuk mendapatkan nomor baris (index)
        for index, row in df.iterrows():
            id_baris = index + 1 # ID dimulai dari 1, bukan 0
            tgl = str(row['Waktu'])[:10] 
            item = str(row['Item'])[:12] 
            harga = f"{row['Harga']:,}"
            pesan += f"{id_baris:<3} | {tgl:<10} | {item:<12} | {harga}\n"
            
        pesan += "```\n"
        pesan += f"💰 *Total: Rp{total:,}*"
        
        await update.message.reply_text(pesan, parse_mode=ParseMode.MARKDOWN)
    else:
        await update.message.reply_text("Belum ada data pengeluaran saat ini.")

async def hapus(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if os.path.isfile(FILE_NAME):
        df = pd.read_csv(FILE_NAME)
        if not df.empty:
            item_dihapus = df.iloc[-1]['Item']
            harga_dihapus = df.iloc[-1]['Harga']
            
            df = df.iloc[:-1]
            df.to_csv(FILE_NAME, index=False)
            
            await update.message.reply_text(f"🗑️ Data terakhir dibatalkan:\n{item_dihapus} - Rp{harga_dihapus:,}")
        else:
            await update.message.reply_text("Data pengeluaran sudah kosong.")
    else:
        await update.message.reply_text("Belum ada file data.")

# --- INI ADALAH FUNGSI BARU UNTUK MENGHAPUS BERDASARKAN ID ---
async def hapus_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Mengecek apakah user memasukkan angka setelah perintah (misal: /hapus_id 3)
    if not context.args:
        await update.message.reply_text("⚠️ Masukkan nomor ID yang ingin dihapus.\nContoh: /hapus_id 3")
        return

    try:
        target_id = int(context.args[0])
        
        if os.path.isfile(FILE_NAME):
            df = pd.read_csv(FILE_NAME)
            
            # Cek apakah nomor ID valid (tidak kurang dari 1 atau lebih dari jumlah data)
            if target_id < 1 or target_id > len(df):
                await update.message.reply_text(f"❌ Nomor ID {target_id} tidak ditemukan di tabel.")
                return
            
            # Pandas menggunakan index dari 0, jadi ID kita kurangi 1
            index_pandas = target_id - 1
            
            item_dihapus = df.iloc[index_pandas]['Item']
            harga_dihapus = df.iloc[index_pandas]['Harga']
            
            # Menghapus baris spesifik dan mereset nomor index
            df = df.drop(index_pandas).reset_index(drop=True)
            df.to_csv(FILE_NAME, index=False)
            
            await update.message.reply_text(f"🗑️ Berhasil menghapus ID {target_id}:\n{item_dihapus} - Rp{harga_dihapus:,}")
        else:
            await update.message.reply_text("Belum ada file data.")
    except ValueError:
        await update.message.reply_text("❌ Format salah. Pastikan menggunakan angka.\nContoh: /hapus_id 3")

if __name__ == '__main__':
    # MASUKKAN TOKEN KAMU LAGI DI SINI
    app = ApplicationBuilder().token('8772045992:AAHiI7tn7LEDSBLo_9qd3dCRvSYH_4qP3fY').build()
    
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('rekap', rekap))
    app.add_handler(CommandHandler('hapus', hapus))
    # Mendaftarkan perintah baru
    app.add_handler(CommandHandler('hapus_id', hapus_id))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), catat))
    
    print("Bot sudah diperbarui! Tekan Ctrl + C untuk mematikan.")
    app.run_polling()