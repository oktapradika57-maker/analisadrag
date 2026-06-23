import streamlit as st
import pandas as pd
import plotly.express as px

# Konfigurasi halaman Web App
st.set_page_config(page_title="AI Analisa Laporan Keuangan", layout="wide")

st.title("📊 AI Analisis Keuangan: Drag & Drop File Excel")
st.write("Unggah file Excel Anda untuk menghitung otomatis Modal, Income, dan Laba Bersih beserta grafiknya.")

# Komponen Drag and Drop File
uploaded_file = st.file_uploader("Seret dan taruh (drag & drop) file Excel di sini", type=["xlsx", "xls"])

if uploaded_file is not None:
    try:
        # Membaca data dari sheet data (mengasumsikan tabel dimulai dari baris yang tepat)
        df = pd.read_excel(uploaded_file, sheet_name="Data Transaksi", skiprows=1)
        
        # Membersihkan kolom kosong akibat formatting template
        df = df.dropna(subset=['Bulan'])
        df = df[df['Bulan'] != 'Total'] # Hapus baris total agar tidak merusak grafik
        
        # Pastikan tipe data numerik
        df['Pendapatan (Income)'] = pd.to_numeric(df['Pendapatan (Income)'])
        df['Modal (Capital)'] = pd.to_numeric(df['Modal (Capital)'])
        
        # Perhitungan Otomatis oleh AI / Sistem
        df['Laba Bersih'] = df['Pendapatan (Income)'] - df['Modal (Capital)']
        
        total_income = df['Pendapatan (Income)'].sum()
        total_modal = df['Modal (Capital)'].sum()
        total_laba = df['Laba Bersih'].sum()
        
        # Tampilan Ringkasan Berupa Kpi Metric Cards
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Pendapatan (Income)", f"Rp {total_income:,.0f}")
        col2.metric("Total Modal (Capital)", f"Rp {total_modal:,.0f}")
        col3.metric("Total Laba Bersih", f"Rp {total_laba:,.0f}", delta=f"Margin: {total_laba/total_income*100:.1f}%")
        
        st.markdown("---")
        
        # Tampilan Grafik Visualisasi Interaktif
        st.subheader("📈 Grafik Tren Performa Keuangan Bulanan")
        
        # Transformasi data agar cocok untuk grafik multi-bar (Plotly)
        df_melted = df.melt(id_vars=['Bulan'], 
                            value_vars=['Pendapatan (Income)', 'Modal (Capital)', 'Laba Bersih'],
                            var_name='Kategori', value_name='Jumlah (Rupiah)')
        
        fig = px.bar(df_melted, x='Bulan', y='Jumlah (Rupiah)', color='Kategori',
                     barmode='group', title="Perbandingan Bulanan",
                     color_discrete_map={
                         'Pendapatan (Income)': '#2ecc71',
                         'Modal (Capital)': '#e74c3c',
                         'Laba Bersih': '#3498db'
                     })
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Tampilkan tabel data mentah di bawahnya
        st.subheader("📋 Data Mentah Hasil Analisis")
        st.dataframe(df[['Bulan', 'Pendapatan (Income)', 'Modal (Capital)', 'Laba Bersih']].style.format({
            'Pendapatan (Income)': 'Rp {:,.0f}',
            'Modal (Capital)': 'Rp {:,.0f}',
            'Laba Bersih': 'Rp {:,.0f}'
        }))
        
    except Exception as e:
        st.error(f"Gagal memproses file. Pastikan struktur file sesuai dengan template. Error: {e}")
